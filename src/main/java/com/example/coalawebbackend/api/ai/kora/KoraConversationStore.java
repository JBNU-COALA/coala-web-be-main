package com.example.coalawebbackend.api.ai.kora;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
public class KoraConversationStore {
    private static final Duration HISTORY_TTL = Duration.ofDays(7);
    private static final Duration LOCK_TTL = Duration.ofMinutes(3);
    private static final DefaultRedisScript<Long> RELEASE = new DefaultRedisScript<>(
            "if redis.call('get',KEYS[1]) == ARGV[1] then return redis.call('del',KEYS[1]) else return 0 end", Long.class);
    private static final DefaultRedisScript<Long> SAVE = new DefaultRedisScript<>(
            "if redis.call('get',KEYS[1]) ~= ARGV[1] then return 0 end "
                    + "redis.call('set',KEYS[2],ARGV[2],'EX',ARGV[3]); return 1", Long.class);
    private final StringRedisTemplate redis;
    private final ObjectMapper mapper = new ObjectMapper();

    public String acquire(Long userId) {
        String token = UUID.randomUUID().toString();
        if (!Boolean.TRUE.equals(redis.opsForValue().setIfAbsent(lockKey(userId), token, LOCK_TTL))) {
            throw new CustomException(ErrorCode.RATE_LIMITED);
        }
        return token;
    }

    public List<KoraDtos.Message> read(Long userId) {
        String json = redis.opsForValue().get(historyKey(userId));
        if (json == null) { return List.of(); }
        try {
            return mapper.readValue(json, KoraDtos.Conversation.class).messages();
        } catch (Exception exception) {
            throw new IllegalStateException("Cannot read Kora conversation");
        }
    }

    public void save(Long userId, String token, List<KoraDtos.Message> messages) {
        try {
            List<KoraDtos.Message> bounded = messages.subList(Math.max(0, messages.size() - 12), messages.size());
            String json = mapper.writeValueAsString(new KoraDtos.Conversation(bounded));
            Long saved = redis.execute(SAVE, List.of(lockKey(userId), historyKey(userId)), token, json,
                    String.valueOf(HISTORY_TTL.toSeconds()));
            if (!Long.valueOf(1).equals(saved)) { throw new IllegalStateException("Kora conversation lease expired"); }
        } catch (com.fasterxml.jackson.core.JsonProcessingException exception) {
            throw new IllegalStateException("Cannot save Kora conversation");
        }
    }

    public void clear(Long userId) {
        String token = acquire(userId);
        try { redis.delete(historyKey(userId)); }
        finally { release(userId, token); }
    }

    public void release(Long userId, String token) {
        redis.execute(RELEASE, List.of(lockKey(userId)), token);
    }

    private String historyKey(Long userId) { return "kora:{" + userId + "}:history"; }
    private String lockKey(Long userId) { return "kora:{" + userId + "}:lock"; }
}
