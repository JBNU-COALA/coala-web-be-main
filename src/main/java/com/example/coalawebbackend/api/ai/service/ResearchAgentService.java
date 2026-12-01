package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.ai.dto.ResearchEventsResponse;
import com.example.coalawebbackend.api.ai.dto.ResearchRunRequest;
import com.example.coalawebbackend.api.ai.dto.ResearchRunResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.net.http.HttpClient;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Service
public class ResearchAgentService {
    private static final int MAX_RESPONSE_BYTES = 512 * 1024;
    private static final Set<String> STATUSES = Set.of("queued", "running", "succeeded", "failed", "cancelled");
    private static final Set<String> SAFE_ERRORS = Set.of(
            "queue_timeout", "interrupted", "run_timeout", "internal_error", "model_not_configured",
            "model_response_incomplete", "model_response_invalid", "model_response_too_large",
            "model_timeout", "model_http_error", "token_budget_exhausted", "step_limit_exhausted",
            "tool_loop_detected", "tool_result_too_large", "tool_not_allowed", "evidence_not_retrieved",
            "unretrieved_citation", "citation_required"
    );
    private static final Map<String, Set<String>> EVENT_FIELDS = Map.ofEntries(
            Map.entry("queued", Set.of()), Map.entry("running", Set.of("queue_wait_ms")),
            Map.entry("model_completed", Set.of("step", "tokens", "elapsed_ms")),
            Map.entry("tool_completed", Set.of("name", "records", "cached", "elapsed_ms")),
            Map.entry("action_rejected", Set.of("code")), Map.entry("stage_changed", Set.of("stage")),
            Map.entry("budget_updated", Set.of("step", "remaining_steps", "remaining_tokens")),
            Map.entry("context_compacted", Set.of("before_bytes", "after_bytes", "dropped_turns")),
            Map.entry("evidence_verified", Set.of("scope", "sources", "records")),
            Map.entry("succeeded", Set.of()), Map.entry("failed", Set.of("error")),
            Map.entry("cancelled", Set.of())
    );
    private final ObjectMapper mapper = new ObjectMapper();
    private final RestClient client;
    private final boolean configured;

    public ResearchAgentService(
            RestClient.Builder builder,
            @Value("${app.ai.research.base-url:}") String baseUrl,
            @Value("${app.ai.research.service-token:}") String serviceToken
    ) {
        configured = !baseUrl.isBlank() && !serviceToken.isBlank();
        var factory = new JdkClientHttpRequestFactory(HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(3)).followRedirects(HttpClient.Redirect.NEVER).build());
        factory.setReadTimeout(Duration.ofSeconds(10));
        client = builder.clone().requestFactory(factory)
                .baseUrl(configured ? validBaseUrl(baseUrl) : "http://127.0.0.1:1")
                .defaultHeaders(headers -> headers.setBearerAuth(serviceToken)).build();
    }

    public ResearchRunResponse submit(String userId, String idempotencyKey, ResearchRunRequest request) {
        String subject = subject(userId);
        if (idempotencyKey == null || !idempotencyKey.matches("[A-Za-z0-9_.:-]{1,128}")
                || request == null || request.prompt() == null || request.prompt().isBlank()
                || request.prompt().length() > 8000) {
            throw new CustomException(ErrorCode.VALIDATION_FAILED);
        }
        JsonNode run = exchange(HttpMethod.POST, "/v1/runs", subject, idempotencyKey,
                Map.of("prompt", request.prompt(), "engine", "native"));
        return run(run, subject, null);
    }

    public ResearchRunResponse retrieve(String userId, String id) {
        String subject = subject(userId);
        return run(exchange(HttpMethod.GET, path(id), subject, null, null), subject, id);
    }

    public ResearchRunResponse cancel(String userId, String id) {
        String subject = subject(userId);
        return run(exchange(HttpMethod.POST, path(id) + "/cancel", subject, null, null), subject, id);
    }

    public ResearchEventsResponse events(String userId, String id, long after) {
        if (after < 0) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        String subject = subject(userId);
        JsonNode root = exchange(HttpMethod.GET, path(id) + "/events?after=" + after, subject, null, null);
        JsonNode rows = root.path("events");
        if (!rows.isArray() || rows.size() > 200) throw unavailable();
        List<ResearchEventsResponse.Event> events = new ArrayList<>();
        long cursor = after;
        for (JsonNode row : rows) {
            long seq = nonNegative(row, "seq");
            if (seq <= cursor) throw unavailable();
            cursor = seq;
            String kind = text(row, "kind", 80);
            // Unknown future events still advance the cursor without exposing arbitrary payloads.
            if (!EVENT_FIELDS.containsKey(kind)) continue;
            Map<String, Object> data = new LinkedHashMap<>();
            for (String key : EVENT_FIELDS.get(kind)) {
                JsonNode value = row.path("data").path(key);
                if (value.isMissingNode() || value.isNull()) continue;
                Object projected = eventValue(key, value);
                if (projected != null) data.put(key, projected);
            }
            events.add(new ResearchEventsResponse.Event(seq, timestamp(row, "at"), kind, Map.copyOf(data)));
        }
        return new ResearchEventsResponse(List.copyOf(events), cursor);
    }

    private JsonNode exchange(HttpMethod method, String path, String subject, String idempotencyKey, Object body) {
        if (!configured) throw unavailable();
        try {
            var request = client.method(method).uri(path).accept(MediaType.APPLICATION_JSON)
                    .header("X-Coala-Subject", subject);
            if (idempotencyKey != null) request.header("Idempotency-Key", idempotencyKey);
            if (body != null) request.contentType(MediaType.APPLICATION_JSON).body(body);
            return request.exchange((sent, response) -> {
                int status = response.getStatusCode().value();
                if (status == 404) throw new CustomException(ErrorCode.RESOURCE_NOT_FOUND);
                if (status == 409) throw new CustomException(ErrorCode.AI_RESEARCH_CONFLICT);
                if (status == 429) throw new CustomException(ErrorCode.RATE_LIMITED);
                if (status != 200 && status != 202) throw unavailable();
                byte[] bytes = response.getBody().readNBytes(MAX_RESPONSE_BYTES + 1);
                if (bytes.length > MAX_RESPONSE_BYTES) throw unavailable();
                JsonNode result = mapper.readTree(bytes);
                if (result == null || !result.isObject()) throw unavailable();
                return result;
            });
        } catch (RestClientException | IllegalArgumentException exception) {
            // Do not log request headers, provider response bodies, or exception messages.
            throw unavailable();
        }
    }

    private ResearchRunResponse run(JsonNode run, String subject, String expectedId) {
        if (!subject.equals(run.path("subject").asText())
                || !"native".equals(run.path("request").path("engine").asText())) {
            throw new CustomException(ErrorCode.RESOURCE_NOT_FOUND);
        }
        String id = text(run, "id", 32);
        if (!id.matches("[a-f0-9]{32}") || (expectedId != null && !expectedId.equals(id))) throw unavailable();
        String status = text(run, "status", 16);
        if (!STATUSES.contains(status)) throw unavailable();
        ResearchRunResponse.Result result = null;
        if (!run.path("result").isNull() && !run.path("result").isMissingNode()) {
            JsonNode answer = run.path("result");
            JsonNode sources = answer.path("citations");
            if (!sources.isArray() || sources.size() > 30 || !answer.path("evidence_checked").isBoolean()) throw unavailable();
            List<String> citations = new ArrayList<>();
            for (JsonNode source : sources) {
                if (!source.isTextual() || source.asText().length() > 4096) throw unavailable();
                citations.add(source.asText());
            }
            result = new ResearchRunResponse.Result(text(answer, "answer", 16000), List.copyOf(citations),
                    answer.path("evidence_checked").booleanValue(), text(answer, "model", 200),
                    nonNegative(answer, "steps"), nonNegative(answer, "tokens"));
        }
        if ("succeeded".equals(status) && result == null) throw unavailable();
        return new ResearchRunResponse(id, status, timestamp(run, "created"), timestamp(run, "updated"),
                result, run.path("error").isTextual() ? safeError(run.path("error").asText()) : null);
    }

    private static Object eventValue(String key, JsonNode value) {
        if ("error".equals(key)) return safeError(value.asText());
        if ("name".equals(key)) return Set.of("search_publications", "get_publication").contains(value.asText()) ? value.asText() : null;
        if ("code".equals(key)) return "invalid_action".equals(value.asText()) ? "invalid_action" : null;
        if ("stage".equals(key)) return Set.of("researching", "verifying").contains(value.asText()) ? value.asText() : null;
        if ("scope".equals(key)) return "source_membership".equals(value.asText()) ? "source_membership" : null;
        if ("cached".equals(key)) return value.isBoolean() ? value.booleanValue() : null;
        return value.isIntegralNumber() && value.canConvertToLong() && value.longValue() >= 0 ? value.longValue() : null;
    }

    private static String safeError(String code) {
        return SAFE_ERRORS.contains(code) ? code : "research_failed";
    }

    private static String subject(String userId) {
        try {
            if (userId == null || !userId.matches("[1-9][0-9]{0,18}")) throw new NumberFormatException();
            return "user:" + Long.parseLong(userId);
        } catch (NumberFormatException exception) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
    }

    private static String path(String id) {
        if (id == null || !id.matches("[a-f0-9]{32}")) throw new CustomException(ErrorCode.RESOURCE_NOT_FOUND);
        return "/v1/runs/" + id;
    }

    private static String text(JsonNode node, String key, int limit) {
        JsonNode value = node.path(key);
        if (!value.isTextual() || value.asText().length() > limit) throw unavailable();
        return value.asText();
    }

    private static long nonNegative(JsonNode node, String key) {
        JsonNode value = node.path(key);
        if (!value.isIntegralNumber() || !value.canConvertToLong() || value.longValue() < 0) throw unavailable();
        return value.longValue();
    }

    private static Instant timestamp(JsonNode node, String key) {
        JsonNode value = node.path(key);
        double seconds = value.asDouble(-1);
        if (!value.isNumber() || !Double.isFinite(seconds) || seconds < 0 || seconds > 253402300799L) throw unavailable();
        return Instant.ofEpochMilli((long) (seconds * 1000));
    }

    private static String validBaseUrl(String baseUrl) {
        URI uri = URI.create(baseUrl);
        if (!Set.of("http", "https").contains(uri.getScheme()) || uri.getHost() == null
                || uri.getUserInfo() != null || uri.getQuery() != null || uri.getFragment() != null
                || (uri.getPath() != null && !uri.getPath().isEmpty() && !"/".equals(uri.getPath()))) {
            throw new IllegalArgumentException("Invalid research service base URL");
        }
        return baseUrl;
    }

    private static CustomException unavailable() {
        return new CustomException(ErrorCode.AI_SERVICE_UNAVAILABLE);
    }
}
