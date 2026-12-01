package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.example.coalawebbackend.api.ai.dto.ResearchRunRequest;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.web.client.RestClient;

class ResearchAgentServiceTest {
    private static final String ID = "a".repeat(32);
    private static final String RUN = """
            {"id":"%s","subject":"user:42","request":{"engine":"native","prompt":"연구 질문"},
             "status":"queued","created":1796083200.25,"updated":1796083201,"result":null,"error":null}
            """.formatted(ID);
    private final ObjectMapper mapper = new ObjectMapper();
    private final List<Captured> captured = new CopyOnWriteArrayList<>();
    private HttpServer server;
    private ResearchAgentService service;
    private volatile int responseStatus;
    private volatile String responseBody;

    @BeforeEach
    void startServer() throws Exception {
        responseStatus = 200;
        responseBody = RUN;
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", exchange -> {
            captured.add(new Captured(exchange.getRequestMethod(), exchange.getRequestURI().toString(),
                    Map.copyOf(exchange.getRequestHeaders()), new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8)));
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            if (responseStatus == 302) exchange.getResponseHeaders().set("Location", baseUrl() + "/redirect-target");
            byte[] bytes = responseBody.getBytes(StandardCharsets.UTF_8);
            exchange.sendResponseHeaders(responseStatus, bytes.length);
            try (var output = exchange.getResponseBody()) { output.write(bytes); }
        });
        server.start();
        service = new ResearchAgentService(RestClient.builder(), baseUrl(), "synthetic-service-token");
    }

    @AfterEach
    void stopServer() {
        server.stop(0);
    }

    @Test
    void nativeSubmitForwardsStableIdempotencyAndServerDerivedOwner() throws Exception {
        responseStatus = 202;
        var request = new ResearchRunRequest("공개 논문을 찾아 주세요");
        var first = service.submit("42", "research-retry-1", request);
        var retry = service.submit("42", "research-retry-1", request);
        assertThat(retry).isEqualTo(first);
        assertThat(first.id()).isEqualTo(ID);
        assertThat(first.createdAt().toString()).endsWith("00.250Z");
        assertThat(captured).hasSize(2);
        for (Captured sent : captured) {
            assertThat(sent.method()).isEqualTo("POST");
            assertThat(sent.path()).isEqualTo("/v1/runs");
            assertThat(sent.header("Authorization")).isEqualTo("Bearer synthetic-service-token");
            assertThat(sent.header("X-Coala-Subject")).isEqualTo("user:42");
            assertThat(sent.header("Idempotency-Key")).isEqualTo("research-retry-1");
            var json = mapper.readTree(sent.body());
            assertThat(json.path("engine").asText()).isEqualTo("native");
            assertThat(json.path("prompt").asText()).isEqualTo(request.prompt());
            assertThat(json.has("subject")).isFalse();
        }
    }

    @Test
    void retrievalAndCancellationRemainScopedToCaller() {
        service.retrieve("42", ID);
        service.cancel("42", ID);
        assertThat(captured).extracting(Captured::path).containsExactly("/v1/runs/" + ID, "/v1/runs/" + ID + "/cancel");
        assertThat(captured).extracting(row -> row.header("X-Coala-Subject")).containsOnly("user:42");
        responseBody = RUN.replace("user:42", "user:99");
        assertCode(() -> service.retrieve("42", ID), ErrorCode.RESOURCE_NOT_FOUND);
        responseBody = RUN.replace("\"native\"", "\"hermes\"");
        assertCode(() -> service.cancel("42", ID), ErrorCode.RESOURCE_NOT_FOUND);
    }

    @Test
    void completedResultMapsOnlyTheDocumentedPublicFields() throws Exception {
        var run = (com.fasterxml.jackson.databind.node.ObjectNode) mapper.readTree(RUN);
        run.put("status", "succeeded");
        var answer = run.putObject("result");
        answer.put("answer", "자료에서 찾은 연구 내용").put("evidence_checked", true).put("model", "test-model")
                .put("steps", 3).put("tokens", 500).put("credentials", "never expose");
        answer.putArray("citations").add("https://example.org/paper");
        responseBody = run.toString();
        var result = service.retrieve("42", ID);
        assertThat(result.status()).isEqualTo("succeeded");
        assertThat(result.result().evidenceChecked()).isTrue();
        assertThat(result.result().citations()).containsExactly("https://example.org/paper");
        assertThat(result.result().tokens()).isEqualTo(500);
        assertThat(result.toString()).doesNotContain("user:42", "credentials", "never expose");
    }

    @Test
    void eventProjectionStripsUnknownFieldsAndAdvancesAcrossUnknownEvents() {
        responseBody = """
                {"events":[
                  {"seq":7,"at":1796083200,"kind":"tool_completed","data":{"name":"search_publications","records":2,"cached":false,"elapsed_ms":10,"authorization":"SECRET","arguments":{"private":"data"}}},
                  {"seq":8,"at":1796083201,"kind":"evidence_verified","data":{"scope":"source_membership","sources":2,"records":2}},
                  {"seq":9,"at":1796083202,"kind":"future_private_debug","data":{"secret":"SECRET"}}
                ]}
                """;
        var response = service.events("42", ID, 6);
        assertThat(response.nextAfter()).isEqualTo(9);
        assertThat(response.events()).hasSize(2);
        assertThat(response.events().getFirst().data()).containsEntry("name", "search_publications")
                .containsEntry("records", 2L).doesNotContainKeys("authorization", "arguments");
        assertThat(response.toString()).doesNotContain("SECRET", "future_private_debug");
        assertThat(captured.getFirst().path()).isEqualTo("/v1/runs/" + ID + "/events?after=6");
        assertThat(captured.getFirst().header("X-Coala-Subject")).isEqualTo("user:42");
    }

    @ParameterizedTest
    @CsvSource({"404,RESOURCE_NOT_FOUND", "409,AI_RESEARCH_CONFLICT", "429,RATE_LIMITED",
            "401,AI_SERVICE_UNAVAILABLE", "403,AI_SERVICE_UNAVAILABLE", "422,AI_SERVICE_UNAVAILABLE",
            "500,AI_SERVICE_UNAVAILABLE", "503,AI_SERVICE_UNAVAILABLE", "302,AI_SERVICE_UNAVAILABLE"})
    void upstreamErrorsAreSafeAndRedirectsNeverForwardCredentials(int status, ErrorCode expected) {
        responseStatus = status;
        responseBody = "upstream credentials, internal URL, and stack trace must stay private";
        assertCode(() -> service.retrieve("42", ID), expected);
        assertThat(captured).hasSize(1);
    }

    @Test
    void invalidInputNeverReachesUpstream() {
        assertCode(() -> service.submit("service:coala-maintenance", "key", new ResearchRunRequest("question")), ErrorCode.ACCESS_DENIED);
        assertCode(() -> service.submit("42", "bad key", new ResearchRunRequest("question")), ErrorCode.VALIDATION_FAILED);
        assertCode(() -> service.submit("42", null, new ResearchRunRequest("question")), ErrorCode.VALIDATION_FAILED);
        assertCode(() -> service.submit("42", "key", new ResearchRunRequest(" ")), ErrorCode.VALIDATION_FAILED);
        assertCode(() -> service.submit("42", "key", new ResearchRunRequest("x".repeat(8001))), ErrorCode.VALIDATION_FAILED);
        assertCode(() -> service.retrieve("42", "../capabilities"), ErrorCode.RESOURCE_NOT_FOUND);
        assertCode(() -> service.events("42", ID, -1), ErrorCode.VALIDATION_FAILED);
        assertThat(captured).isEmpty();
    }

    @Test
    void malformedOversizedAndOutOfOrderResponsesFailSafely() {
        for (String body : List.of("not-json", "[]", "x".repeat(512 * 1024 + 1), RUN.replace("queued", "unknown"))) {
            responseBody = body;
            assertCode(() -> service.retrieve("42", ID), ErrorCode.AI_SERVICE_UNAVAILABLE);
        }
        responseBody = "{\"events\":[{\"seq\":4,\"at\":1,\"kind\":\"queued\",\"data\":{}}]}";
        assertCode(() -> service.events("42", ID, 4), ErrorCode.AI_SERVICE_UNAVAILABLE);
    }

    @Test
    void arbitraryRunErrorIsReplacedWithSafeCode() {
        responseBody = RUN.replace("\"error\":null", "\"error\":\"Bearer private-provider-key\"");
        assertThat(service.retrieve("42", ID).error()).isEqualTo("research_failed");
    }

    @Test
    void missingConfigurationDoesNotMakeAnOutboundRequest() {
        var disabled = new ResearchAgentService(RestClient.builder(), "", "");
        assertCode(() -> disabled.retrieve("42", ID), ErrorCode.AI_SERVICE_UNAVAILABLE);
        assertThat(captured).isEmpty();
    }

    private void assertCode(Runnable operation, ErrorCode expected) {
        assertThatThrownBy(operation::run).isInstanceOfSatisfying(CustomException.class,
                error -> assertThat(error.getErrorCode()).isEqualTo(expected));
    }

    private String baseUrl() { return "http://127.0.0.1:" + server.getAddress().getPort(); }

    private record Captured(String method, String path, Map<String, List<String>> headers, String body) {
        String header(String name) {
            return headers.entrySet().stream().filter(entry -> entry.getKey().equalsIgnoreCase(name))
                    .map(entry -> entry.getValue().getFirst()).findFirst().orElse(null);
        }
    }
}
