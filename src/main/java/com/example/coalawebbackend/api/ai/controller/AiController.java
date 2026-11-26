package com.example.coalawebbackend.api.ai.controller;

import com.example.coalawebbackend.api.ai.dto.AiChatRequest;
import com.example.coalawebbackend.api.ai.dto.AiChatResponse;
import com.example.coalawebbackend.api.ai.dto.ContestDigestResponse;
import com.example.coalawebbackend.api.ai.service.ContestDigestService;
import com.example.coalawebbackend.api.ai.service.HermesAgentService;
import com.example.coalawebbackend.api.ai.service.JpuChatService;
import com.example.coalawebbackend.common.ratelimit.RateLimitService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.time.Duration;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/ai")
public class AiController {

    private final JpuChatService jpuChatService;
    private final HermesAgentService hermesAgentService;
    private final ContestDigestService contestDigestService;
    private final RateLimitService rateLimitService;

    @PostMapping("/chat")
    public ResponseEntity<AiChatResponse> chat(
            @Valid @RequestBody AiChatRequest request,
            @AuthenticationPrincipal String userId,
            HttpServletRequest httpRequest
    ) {
        rateLimitService.check(httpRequest, "ai:chat:" + userId, 10, Duration.ofMinutes(1));
        return ResponseEntity.ok(jpuChatService.chat(request.message()));
    }

    @PostMapping("/agent")
    public ResponseEntity<AiChatResponse> runAgent(
            @Valid @RequestBody AiChatRequest request,
            @AuthenticationPrincipal String userId,
            HttpServletRequest httpRequest
    ) {
        rateLimitService.check(httpRequest, "ai:agent:" + userId, 3, Duration.ofMinutes(1));
        return ResponseEntity.ok(hermesAgentService.run(request.message()));
    }

    @GetMapping("/contests/latest")
    public ResponseEntity<ContestDigestResponse> getLatestContestDigest() {
        return ResponseEntity.ok(contestDigestService.getLatest());
    }
}
