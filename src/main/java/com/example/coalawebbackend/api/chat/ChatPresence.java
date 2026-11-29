package com.example.coalawebbackend.api.chat;

import java.time.Duration;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
public class ChatPresence {
    private final StringRedisTemplate redis;
    private static final DefaultRedisScript<Long> TOUCH = new DefaultRedisScript<>("""
            redis.call('ZREMRANGEBYSCORE', KEYS[1], '-inf', ARGV[1])
            redis.call('ZADD', KEYS[1], ARGV[2], ARGV[3])
            redis.call('PEXPIRE', KEYS[1], 120000)
            return 1
            """, Long.class);

    public record Status(Long userId, boolean online) {}

    public void touch(Long userId, String connectionId) {
        long now = System.currentTimeMillis();
        redis.execute(TOUCH, List.of(key(userId)), Long.toString(now),
                Long.toString(now + Duration.ofSeconds(60).toMillis()), connectionId);
    }

    public void remove(Long userId, String connectionId) {
        redis.opsForZSet().remove(key(userId), connectionId);
    }

    public Status status(Long userId) {
        Long count = redis.opsForZSet().count(key(userId), System.currentTimeMillis() + 1, Double.POSITIVE_INFINITY);
        return new Status(userId, count != null && count > 0);
    }

    private String key(Long userId) { return "chat:presence:" + userId; }
}
