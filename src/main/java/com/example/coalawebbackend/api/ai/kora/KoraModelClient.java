package com.example.coalawebbackend.api.ai.kora;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** Provider transport only; tool execution and identity stay inside the application. */
@Component
public class KoraModelClient {
    private final RestClient client;
    private final String apiKey;
    private final String model;
    private final String protocol;
    private final String reasoning;
    private final ObjectMapper mapper = new ObjectMapper();

    public KoraModelClient(RestClient.Builder builder,
            @Value("${app.ai.kora.base-url:https://api.openai.com/v1}") String baseUrl,
            @Value("${app.ai.kora.api-key:}") String apiKey,
            @Value("${app.ai.kora.model:gpt-6.2-sol}") String model,
            @Value("${app.ai.kora.protocol:responses}") String protocol,
            @Value("${app.ai.kora.reasoning:medium}") String reasoning) {
        if (!List.of("responses", "chat-completions").contains(protocol)) {
            throw new IllegalArgumentException("KORA_PROTOCOL must be responses or chat-completions");
        }
        if (!baseUrl.startsWith("https://") && !baseUrl.startsWith("http://localhost:")
                && !baseUrl.startsWith("http://127.0.0.1:")) {
            throw new IllegalArgumentException("Kora requires HTTPS outside local development");
        }
        this.apiKey = apiKey;
        this.model = model;
        this.protocol = protocol;
        this.reasoning = reasoning;
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(Duration.ofSeconds(5));
        factory.setReadTimeout(Duration.ofSeconds(30));
        this.client = builder.requestFactory(factory).baseUrl(baseUrl)
                .defaultHeaders(headers -> headers.setBearerAuth(apiKey)).build();
    }

    public boolean configured() { return !apiKey.isBlank() && !apiKey.equals("disabled"); }
    public String model() { return model; }

    public List<JsonNode> start(String instructions, List<KoraDtos.Message> history, String message) {
        List<JsonNode> input = new ArrayList<>();
        input.add(mapper.valueToTree(Map.of("role", "responses".equals(protocol) ? "developer" : "system",
                "content", instructions)));
        for (KoraDtos.Message previous : history) {
            input.add(mapper.valueToTree(Map.of("role", previous.role(), "content", previous.content())));
        }
        input.add(mapper.valueToTree(Map.of("role", "user", "content", message)));
        return input;
    }

    public Turn complete(List<JsonNode> input, boolean allowTools) {
        if (!configured()) { throw new IllegalStateException("Kora is not configured"); }
        boolean responses = "responses".equals(protocol);
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("model", model);
        body.put(responses ? "input" : "messages", input);
        body.put("store", false);
        body.put(responses ? "max_output_tokens" : "max_tokens", 2048);
        body.put("tool_choice", allowTools ? "auto" : "none");
        body.put("tools", KoraToolDefinitions.tools(responses));
        if (responses) {
            body.put("include", List.of("reasoning.encrypted_content"));
            body.put("reasoning", Map.of("effort", reasoning));
        }
        JsonNode result;
        try {
            // Explicit JSON avoids mixing Spring Boot 4's Jackson 3 converter with Jackson 2 tree nodes.
            String json = client.post().uri(responses ? "/responses" : "/chat/completions")
                    .contentType(org.springframework.http.MediaType.APPLICATION_JSON)
                    .body(mapper.writeValueAsString(body)).retrieve().body(String.class);
            result = json == null ? null : mapper.readTree(json);
        } catch (com.fasterxml.jackson.core.JsonProcessingException exception) {
            throw new IllegalStateException("Invalid provider JSON");
        }
        if (result == null || result.hasNonNull("error")) {
            throw new IllegalStateException("Empty or failed provider response");
        }
        List<JsonNode> continuation = new ArrayList<>();
        List<ToolCall> calls = new ArrayList<>();
        StringBuilder text = new StringBuilder();
        if (responses) {
            if (!"completed".equals(result.path("status").asText())) {
                throw new IllegalStateException("Incomplete provider response");
            }
            for (JsonNode item : result.path("output")) {
                continuation.add(item);
                if ("function_call".equals(item.path("type").asText())) {
                    calls.add(new ToolCall(item.path("call_id").asText(), item.path("name").asText(),
                            item.path("arguments").asText()));
                }
                for (JsonNode part : item.path("content")) {
                    if ("output_text".equals(part.path("type").asText())) { text.append(part.path("text").asText()); }
                }
            }
        } else {
            JsonNode choice = result.path("choices").path(0);
            String finish = choice.path("finish_reason").asText();
            if (!List.of("stop", "tool_calls").contains(finish)) {
                throw new IllegalStateException("Incomplete provider response");
            }
            JsonNode message = choice.path("message");
            continuation.add(message);
            text.append(message.path("content").asText(""));
            for (JsonNode call : message.path("tool_calls")) {
                calls.add(new ToolCall(call.path("id").asText(), call.path("function").path("name").asText(),
                        call.path("function").path("arguments").asText()));
            }
        }
        return new Turn(text.toString(), calls, continuation, result.path("usage").path("total_tokens").asLong());
    }

    public JsonNode toolOutput(ToolCall call, Object result) {
        try {
            String json = mapper.writeValueAsString(result);
            return mapper.valueToTree("responses".equals(protocol)
                    ? Map.of("type", "function_call_output", "call_id", call.id(), "output", json)
                    : Map.of("role", "tool", "tool_call_id", call.id(), "content", json));
        } catch (Exception exception) {
            throw new IllegalStateException("Cannot encode tool result");
        }
    }

    public record ToolCall(String id, String name, String arguments) {}
    public record Turn(String text, List<ToolCall> calls, List<JsonNode> continuation, long tokens) {}
}
