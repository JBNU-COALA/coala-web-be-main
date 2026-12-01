package com.example.coalawebbackend.api.notification.realtime;

import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Component @RequiredArgsConstructor
public class NotificationStream {
    private final JwtTokenProvider tokens;
    private final LogoutTokenStore blacklist;
    private final Set<Connection> connections = ConcurrentHashMap.newKeySet();
    private record Connection(Long userId, String token, SseEmitter emitter) {}

    public SseEmitter connect(Long userId, String token) {
        // Periodic reconnection rechecks account/consent through the HTTP security filters.
        var emitter = new SseEmitter(Math.min(60000L, Math.max(1L, tokens.getRemainingExpirationMillis(token))));
        var connection = new Connection(userId, token, emitter);
        connections.add(connection);
        emitter.onCompletion(() -> connections.remove(connection));
        emitter.onTimeout(() -> { connections.remove(connection); emitter.complete(); });
        emitter.onError(error -> connections.remove(connection));
        send(connection, "ready");
        return emitter;
    }
    public void changed(Long userId) {
        connections.stream().filter(c -> c.userId().equals(userId)).forEach(c -> send(c, "changed"));
    }
    public void judgeProgress(Long userId) {
        connections.stream().filter(c -> c.userId().equals(userId)).forEach(c -> send(c, "judge-progress"));
    }
    @Scheduled(fixedDelay = 15000)
    public void heartbeat() { connections.forEach(c -> send(c, "heartbeat")); }

    private void send(Connection connection, String event) {
        try {
            if (!tokens.isAccessToken(connection.token()) || blacklist.isBlacklisted(connection.token())) {
                connections.remove(connection); connection.emitter().complete(); return;
            }
            // Only an invalidation signal, never private notification content.
            connection.emitter().send(SseEmitter.event().name(event).data("{}"));
        } catch (Exception error) {
            connections.remove(connection);
            connection.emitter().completeWithError(error);
        }
    }
}
