package com.example.coalawebbackend.api.ai.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record AiChatRequest(
        @NotBlank(message = "질문은 필수입니다.")
        @Size(max = 8000, message = "질문은 8000자 이하로 입력해주세요.")
        String message
) {
}
