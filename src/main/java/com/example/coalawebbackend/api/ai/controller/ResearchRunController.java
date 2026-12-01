package com.example.coalawebbackend.api.ai.controller;

import com.example.coalawebbackend.api.ai.dto.ResearchEventsResponse;
import com.example.coalawebbackend.api.ai.dto.ResearchRunRequest;
import com.example.coalawebbackend.api.ai.dto.ResearchRunResponse;
import com.example.coalawebbackend.api.ai.service.ResearchAgentService;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.ratelimit.RateLimitService;
import com.example.coalawebbackend.common.response.ApiResponse;
import com.example.coalawebbackend.common.response.ApiResult;
import jakarta.validation.Valid;
import java.time.Duration;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/ai/research/runs")
public class ResearchRunController {
    private final ResearchAgentService researchAgentService;
    private final RateLimitService rateLimitService;

    @PostMapping
    public ResponseEntity<ResearchRunResponse> submit(
            @Valid @RequestBody ResearchRunRequest request,
            @RequestHeader(value = "Idempotency-Key", required = false) String idempotencyKey,
            @AuthenticationPrincipal String userId
    ) {
        rateLimitService.check("ai:research:submit:" + userId, 6, Duration.ofMinutes(1));
        return ResponseEntity.accepted().body(researchAgentService.submit(userId, idempotencyKey, request));
    }

    @GetMapping("/{id}")
    public ResearchRunResponse retrieve(@PathVariable String id, @AuthenticationPrincipal String userId) {
        checkReadRate(userId);
        return researchAgentService.retrieve(userId, id);
    }

    @GetMapping("/{id}/events")
    public ResearchEventsResponse events(
            @PathVariable String id, @RequestParam(defaultValue = "0") long after,
            @AuthenticationPrincipal String userId
    ) {
        checkReadRate(userId);
        return researchAgentService.events(userId, id, after);
    }

    @PostMapping("/{id}/cancel")
    public ResearchRunResponse cancel(@PathVariable String id, @AuthenticationPrincipal String userId) {
        rateLimitService.check("ai:research:cancel:" + userId, 12, Duration.ofMinutes(1));
        return researchAgentService.cancel(userId, id);
    }

    private void checkReadRate(String userId) {
        rateLimitService.check("ai:research:read:" + userId, 120, Duration.ofMinutes(1));
    }

    @ExceptionHandler({HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class})
    public ResponseEntity<ApiResponse<ApiResult>> malformedRequest(Exception ignored) {
        return ApiResponse.onFailure(ErrorCode.VALIDATION_FAILED);
    }
}
