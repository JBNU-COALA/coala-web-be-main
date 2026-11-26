package com.example.coalawebbackend.api.ai.dto;

import java.time.Instant;

public record ContestDigestResponse(String content, Instant updatedAt) {
}
