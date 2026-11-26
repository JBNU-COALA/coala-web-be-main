package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.ai.dto.AiChatResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.fasterxml.jackson.databind.JsonNode;
import java.util.List;
import java.util.Map;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Slf4j
@Service
public class HermesAgentService {

    private final RestClient restClient;

    public HermesAgentService(
            RestClient.Builder restClientBuilder,
            @Value("${app.ai.hermes.base-url}") String baseUrl,
            @Value("${app.ai.hermes.api-key}") String apiKey
    ) {
        this.restClient = restClientBuilder
                .baseUrl(baseUrl)
                .defaultHeaders(headers -> headers.setBearerAuth(apiKey))
                .build();
    }

    public AiChatResponse run(String message) {
        try {
            Map<String, Object> body = Map.of(
                    "model", "hermes-agent",
                    "messages", List.of(Map.of("role", "user", "content", message)),
                    "stream", false
            );

            JsonNode response = restClient.post()
                    .uri("/chat/completions")
                    .body(body)
                    .retrieve()
                    .body(JsonNode.class);

            String content = response == null
                    ? ""
                    : response.path("choices").path(0).path("message").path("content").asText("");
            if (content.isBlank()) {
                throw new IllegalStateException("Hermes returned an empty response");
            }

            return new AiChatResponse(content, "hermes-agent");
        } catch (RestClientException | IllegalStateException exception) {
            log.warn("Hermes agent request failed: {}", exception.getClass().getSimpleName());
            throw new CustomException(ErrorCode.AI_SERVICE_UNAVAILABLE);
        }
    }
}
