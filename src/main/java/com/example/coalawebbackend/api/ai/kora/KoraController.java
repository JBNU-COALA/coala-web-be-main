package com.example.coalawebbackend.api.ai.kora;

import com.example.coalawebbackend.common.ratelimit.RateLimitService;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.time.Duration;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/ai/kora")
public class KoraController {
    private final KoraHarness harness;
    private final KoraConversationStore conversations;
    private final KoraTools tools;
    private final UserService users;
    private final RateLimitService rateLimits;

    @GetMapping("/status")
    public KoraDtos.Status status() { return harness.status(); }

    @PostMapping("/chat")
    public KoraDtos.ChatResponse chat(@Valid @RequestBody KoraDtos.ChatRequest request,
            @AuthenticationPrincipal String userId, HttpServletRequest httpRequest) {
        rateLimits.check(httpRequest, "ai:kora:" + userId, 5, Duration.ofMinutes(1));
        return harness.chat(users.findById(userId), request.message());
    }

    @GetMapping("/conversation")
    public KoraDtos.Conversation conversation(@AuthenticationPrincipal String userId) {
        return new KoraDtos.Conversation(conversations.read(users.findById(userId).getId()));
    }

    @DeleteMapping("/conversation")
    public void clear(@AuthenticationPrincipal String userId) {
        conversations.clear(users.findById(userId).getId());
    }

    @GetMapping("/bookmarks")
    public List<KoraDtos.Source> bookmarks(@AuthenticationPrincipal String userId) {
        return tools.savedSources(users.findById(userId));
    }

    @PutMapping("/bookmarks/{articleId}")
    public KoraDtos.BookmarkResult save(@AuthenticationPrincipal String userId, @PathVariable Long articleId) {
        return tools.save(users.findById(userId), articleId);
    }
}
