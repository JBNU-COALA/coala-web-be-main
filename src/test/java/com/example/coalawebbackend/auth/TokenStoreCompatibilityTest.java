package com.example.coalawebbackend.auth;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.auth.service.EmailVerificationCodeStore;
import com.example.coalawebbackend.common.jwt.*;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.test.util.ReflectionTestUtils;

@EnabledIfEnvironmentVariable(named = "CHAT_REDIS_TEST_PORT", matches = "[0-9]+")
class TokenStoreCompatibilityTest {
    @Test void existingHashesRemainValidAndPurposeKeysAndTtlsArePreserved() {
        var factory = new LettuceConnectionFactory("127.0.0.1", Integer.parseInt(System.getenv("CHAT_REDIS_TEST_PORT")));
        factory.afterPropertiesSet(); factory.start();
        var redis = new StringRedisTemplate(factory);
        String id = UUID.randomUUID().toString();
        String email = id + "@example.invalid";
        // Existing lowercase SHA-256 representation of "abc", independent of the new helper.
        String digest = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
        var keys = List.of("RT:" + id, "EV:" + email, "PR:" + email, "BL:" + digest);
        try {
            var jwt = mock(JwtTokenProvider.class);
            when(jwt.getRefreshTokenExpirationMillis()).thenReturn(120000L);
            var refresh = new RefreshTokenStore(redis, jwt);
            var codes = new EmailVerificationCodeStore(redis);
            ReflectionTestUtils.setField(codes, "ttlMinutes", 2L);
            var logout = new LogoutTokenStore(redis);
            for (String key : keys) redis.opsForValue().set(key, digest, Duration.ofMinutes(2));
            assertThat(refresh.validate(id, "abc")).isTrue();
            assertThat(refresh.validate(id, "different")).isFalse();
            assertThat(codes.validate(" " + email.toUpperCase() + " ", "abc")).isTrue();
            assertThat(codes.validatePasswordReset(email, "abc")).isTrue();
            assertThat(logout.isBlacklisted("abc")).isTrue();
            codes.save(email, "new-code");
            assertThat(codes.validate(email, "abc")).isFalse();
            assertThat(codes.validatePasswordReset(email, "abc")).isTrue();
            refresh.save(id, "abc"); logout.add("abc", 120000);
            assertThat(redis.opsForValue().get("RT:" + id)).isEqualTo(digest);
            for (String key : keys) assertThat(redis.getExpire(key)).isBetween(100L, 120L);
            codes.delete(email); codes.deletePasswordReset(email); refresh.delete(id);
            assertThat(codes.validate(email, "new-code")).isFalse();
            assertThat(codes.validatePasswordReset(email, "abc")).isFalse();
            assertThat(refresh.validate(id, "abc")).isFalse();
        } finally {
            redis.delete(keys); factory.destroy();
        }
    }
}
