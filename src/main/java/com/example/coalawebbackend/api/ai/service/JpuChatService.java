package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.ai.dto.AiChatResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.stereotype.Service;

@Slf4j
@Service
public class JpuChatService {

    private final ChatClient chatClient;

    public JpuChatService(ChatClient.Builder chatClientBuilder) {
        this.chatClient = chatClientBuilder.build();
    }

    public AiChatResponse chat(String message) {
        try {
            String content = chatClient.prompt()
                    .system("You are a concise, helpful Korean university community assistant.")
                    .user(message)
                    .call()
                    .content();

            if (content == null || content.isBlank()) {
                throw new IllegalStateException("JPUShare returned an empty response");
            }

            return new AiChatResponse(content, "jpushare");
        } catch (RuntimeException exception) {
            log.warn("JPUShare chat request failed: {}", exception.getClass().getSimpleName());
            throw new CustomException(ErrorCode.AI_SERVICE_UNAVAILABLE);
        }
    }
}
