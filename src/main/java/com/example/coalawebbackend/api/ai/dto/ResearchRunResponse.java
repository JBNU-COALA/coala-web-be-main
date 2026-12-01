package com.example.coalawebbackend.api.ai.dto;

import java.time.Instant;
import java.util.List;

public record ResearchRunResponse(
        String id, String status, Instant createdAt, Instant updatedAt, Result result, String error
) {
    public record Result(
            String answer, List<String> citations, boolean evidenceChecked, String model, long steps, long tokens
    ) {}
}
