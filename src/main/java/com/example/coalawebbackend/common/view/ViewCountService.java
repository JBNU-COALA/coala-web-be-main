package com.example.coalawebbackend.common.view;

import jakarta.servlet.http.HttpServletRequest;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.time.Instant;
import java.util.HexFormat;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

/**
 * Counts at most one view per viewer and content item during a configurable window.
 * Authenticated viewers are keyed by user id; anonymous viewers use a one-way hash
 * of their network address and user agent so raw request identifiers are not stored.
 */
@Slf4j
@Service
public class ViewCountService {

    private static final int MAX_HEADER_LENGTH = 512;

    private final StringRedisTemplate redisTemplate;
    private final Duration deduplicationWindow;
    private final Map<String, Instant> localFallback = new ConcurrentHashMap<>();

    public ViewCountService(
            StringRedisTemplate redisTemplate,
            @Value("${app.views.deduplication-window:PT30M}") Duration deduplicationWindow
    ) {
        this.redisTemplate = redisTemplate;
        this.deduplicationWindow = deduplicationWindow;
    }

    public boolean shouldCount(
            String contentType,
            String contentId,
            Long authorId,
            Long viewerId,
            HttpServletRequest request
    ) {
        if (viewerId != null && viewerId.equals(authorId)) {
            return false;
        }

        String viewerKey = viewerId != null
                ? "user:" + viewerId
                : "anonymous:" + anonymousFingerprint(request);
        String key = "views:dedupe:" + contentType + ":" + contentId + ":" + viewerKey;

        try {
            Boolean firstView = redisTemplate.opsForValue()
                    .setIfAbsent(key, "1", deduplicationWindow);
            if (firstView != null) {
                return firstView;
            }
        } catch (RuntimeException exception) {
            log.warn("Redis view deduplication unavailable; using local fallback: {}",
                    exception.getClass().getSimpleName());
        }
        return shouldCountLocally(key);
    }

    private boolean shouldCountLocally(String key) {
        Instant now = Instant.now();
        Instant expiresAt = now.plus(deduplicationWindow);
        while (true) {
            Instant existing = localFallback.putIfAbsent(key, expiresAt);
            if (existing == null) {
                return true;
            }
            if (existing.isAfter(now)) {
                return false;
            }
            if (localFallback.replace(key, existing, expiresAt)) {
                return true;
            }
        }
    }

    private String anonymousFingerprint(HttpServletRequest request) {
        String address = request == null ? "unknown" : clientAddress(request);
        String userAgent = request == null ? "unknown" : bounded(request.getHeader("User-Agent"));
        return sha256(address + "\n" + userAgent);
    }

    private String clientAddress(HttpServletRequest request) {
        String forwarded = bounded(request.getHeader("X-Forwarded-For"));
        if (!forwarded.isBlank()) {
            return bounded(forwarded.split(",", 2)[0].trim());
        }
        return bounded(request.getRemoteAddr());
    }

    private String bounded(String value) {
        if (value == null) {
            return "";
        }
        String normalized = value.trim();
        return normalized.length() <= MAX_HEADER_LENGTH
                ? normalized
                : normalized.substring(0, MAX_HEADER_LENGTH);
    }

    private String sha256(String value) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException exception) {
            throw new IllegalStateException("SHA-256 is unavailable", exception);
        }
    }
}
