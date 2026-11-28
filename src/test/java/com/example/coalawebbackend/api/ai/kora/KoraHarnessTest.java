package com.example.coalawebbackend.api.ai.kora;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyList;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.web.client.RestClient;

class KoraHarnessTest {
    private final ObjectMapper mapper = new ObjectMapper();
    private final List<JsonNode> requests = new ArrayList<>();
    private final Queue<String> responses = new ArrayDeque<>();
    private final KoraConversationStore store = mock(KoraConversationStore.class);
    private final KoraTools tools = mock(KoraTools.class);
    private final User user = User.builder().id(7L).build();
    private HttpServer server;
    private KoraModelClient client;

    @BeforeEach
    void setUp() throws Exception {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/v1/", exchange -> {
            requests.add(mapper.readTree(exchange.getRequestBody()));
            byte[] body = responses.remove().getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
        });
        server.start();
        client = client("responses");
        when(store.acquire(7L)).thenReturn("lease");
        when(store.read(7L)).thenReturn(List.of());
    }

    @AfterEach
    void tearDown() { server.stop(0); }

    @Test
    void completesRealHttpToolLoopPreservingReasoningAndAuthenticatedIdentity() throws Exception {
        responses.add("""
                {"status":"completed","output":[
                  {"type":"reasoning","id":"rs_1","encrypted_content":"opaque","summary":[]},
                  {"type":"function_call","call_id":"call_1","name":"my_profile","arguments":"{}"}
                ],"usage":{"total_tokens":20}}
                """);
        responses.add(finalResponse("프로필을 확인했어요."));
        when(tools.execute(eq("my_profile"), any(), eq(user), any())).thenReturn(Map.of("grade", "3"));

        KoraDtos.ChatResponse result = new KoraHarness(client, tools, store).chat(user, "내 학년 알려줘");

        assertThat(result.message().content()).isEqualTo("프로필을 확인했어요.");
        assertThat(result.run().modelCalls()).isEqualTo(2);
        assertThat(result.run().toolCalls()).isEqualTo(1);
        assertThat(result.run().tokens()).isEqualTo(30);
        JsonNode second = requests.get(1);
        assertThat(second.path("input").path(2).path("encrypted_content").asText()).isEqualTo("opaque");
        assertThat(second.path("input").path(4).path("call_id").asText()).isEqualTo("call_1");
        assertThat(second.path("input").path(4).path("output").asText()).contains("grade");
        assertThat(second.path("store").asBoolean()).isFalse();
        assertThat(second.has("temperature")).isFalse();
        verify(tools).execute(eq("my_profile"), eq(mapper.readTree("{}")), eq(user), any());
        verify(store).save(eq(7L), eq("lease"), anyList());
        verify(store).release(7L, "lease");
    }

    @Test
    void incompleteProviderOutputDoesNotSavePartialHistoryAndReleasesLease() {
        responses.add("{\"status\":\"incomplete\",\"output\":[]}");
        assertThatThrownBy(() -> new KoraHarness(client, tools, store).chat(user, "안녕"))
                .isInstanceOfSatisfying(CustomException.class,
                        error -> assertThat(error.getErrorCode()).isEqualTo(ErrorCode.AI_SERVICE_UNAVAILABLE));
        verify(store, never()).save(any(), any(), any());
        verify(store).release(7L, "lease");
    }

    @Test
    void malformedArgumentsAreReturnedAsToolErrorThenModelCanRecover() {
        responses.add(toolResponse("call_1", "my_profile", "not-json"));
        responses.add(finalResponse("다시 확인할게요."));
        new KoraHarness(client, tools, store).chat(user, "프로필");
        assertThat(requests.get(1).path("input").path(3).path("output").asText()).contains("valid JSON object");
        verify(tools, never()).execute(any(), any(), any(), any());
    }

    @Test
    void duplicateCallIdIsRejectedBeforeExecutingSecondBatch() {
        responses.add(toolResponse("same", "my_profile", "{}"));
        responses.add(toolResponse("same", "my_profile", "{}"));
        when(tools.execute(any(), any(), any(), any())).thenReturn(Map.of());
        assertThatThrownBy(() -> new KoraHarness(client, tools, store).chat(user, "프로필"))
                .isInstanceOf(CustomException.class);
        verify(tools).execute(any(), any(), any(), any());
        verify(store, never()).save(any(), any(), any());
    }

    @Test
    void sixthModelCallDisablesToolsAndCannotExecuteAnotherOne() {
        for (int i = 0; i < 6; i++) { responses.add(toolResponse("call_" + i, "my_profile", "{}")); }
        when(tools.execute(any(), any(), any(), any())).thenReturn(Map.of());
        assertThatThrownBy(() -> new KoraHarness(client, tools, store).chat(user, "프로필"))
                .isInstanceOf(CustomException.class);
        assertThat(requests).hasSize(6);
        assertThat(requests.get(5).path("tool_choice").asText()).isEqualTo("none");
        verify(tools, org.mockito.Mockito.times(5)).execute(any(), any(), any(), any());
        verify(store, never()).save(any(), any(), any());
    }

    @Test
    void oversizedToolBatchExecutesNothing() throws Exception {
        List<Map<String, String>> calls = new ArrayList<>();
        for (int i = 0; i < 13; i++) {
            calls.add(Map.of("type", "function_call", "call_id", "c" + i, "name", "my_profile", "arguments", "{}"));
        }
        responses.add(mapper.writeValueAsString(Map.of("status", "completed", "output", calls)));
        assertThatThrownBy(() -> new KoraHarness(client, tools, store).chat(user, "프로필"))
                .isInstanceOf(CustomException.class);
        verify(tools, never()).execute(any(), any(), any(), any());
    }

    @Test
    void chatCompletionsAdapterUsesMatchingToolCallIdAndFinalAnswer() {
        responses.add("""
                {"choices":[{"finish_reason":"tool_calls","message":{"role":"assistant","content":null,
                "tool_calls":[{"id":"chat_1","type":"function","function":{"name":"my_profile","arguments":"{}"}}]}}]}
                """);
        responses.add("""
                {"choices":[{"finish_reason":"stop","message":{"role":"assistant","content":"확인했어요"}}]}
                """);
        when(tools.execute(any(), any(), any(), any())).thenReturn(Map.of("grade", "3"));
        KoraDtos.ChatResponse result = new KoraHarness(client("chat-completions"), tools, store).chat(user, "프로필");
        assertThat(result.message().content()).isEqualTo("확인했어요");
        assertThat(requests.get(1).path("messages").path(3).path("tool_call_id").asText()).isEqualTo("chat_1");
        assertThat(requests.get(0).path("tools").path(0).path("function").path("name").asText()).isEqualTo("search_info");
        assertThat(requests.get(0).has("reasoning")).isFalse();
    }

    @Test
    void sendsOnlyTheAuthenticatedUsersHistory() {
        when(store.read(7L)).thenReturn(List.of(new KoraDtos.Message("user", "이전 질문", List.of(), List.of()),
                new KoraDtos.Message("assistant", "이전 답변", List.of(), List.of())));
        responses.add(finalResponse("안녕하세요"));
        new KoraHarness(client, tools, store).chat(user, "계속");
        assertThat(requests.get(0).path("input").path(1).path("content").asText()).isEqualTo("이전 질문");
        ArgumentCaptor<List<KoraDtos.Message>> history = ArgumentCaptor.forClass(List.class);
        verify(store).save(eq(7L), eq("lease"), history.capture());
        assertThat(history.getValue()).hasSize(4);
    }

    private KoraModelClient client(String protocol) {
        return new KoraModelClient(RestClient.builder(), "http://127.0.0.1:" + server.getAddress().getPort() + "/v1",
                "test-key", "gpt-6.2-sol", protocol, "medium");
    }

    private String finalResponse(String text) {
        return "{\"status\":\"completed\",\"output\":[{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\""
                + text + "\"}]}],\"usage\":{\"total_tokens\":10}}";
    }

    private String toolResponse(String id, String name, String arguments) {
        try {
            return mapper.writeValueAsString(Map.of("status", "completed", "output", List.of(Map.of(
                    "type", "function_call", "call_id", id, "name", name, "arguments", arguments))));
        } catch (Exception e) { throw new AssertionError(e); }
    }
}
