package com.example.coalawebbackend.common.view;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import jakarta.servlet.http.HttpServletRequest;
import java.time.Duration;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;

class ViewCountServiceTest {

    @Test
    void neverCountsTheAuthorsOwnView() {
        StringRedisTemplate redis = mock(StringRedisTemplate.class);
        ViewCountService service = new ViewCountService(redis, Duration.ofMinutes(30));

        assertThat(service.shouldCount("post", "10", 3L, 3L, mock(HttpServletRequest.class)))
                .isFalse();
        verify(redis, never()).opsForValue();
    }

    @Test
    @SuppressWarnings("unchecked")
    void countsAViewerOnlyOnceWithinTheWindow() {
        StringRedisTemplate redis = mock(StringRedisTemplate.class);
        ValueOperations<String, String> values = mock(ValueOperations.class);
        HttpServletRequest request = mock(HttpServletRequest.class);
        when(redis.opsForValue()).thenReturn(values);
        when(values.setIfAbsent(anyString(), anyString(), any(Duration.class)))
                .thenReturn(true, false);
        when(request.getRemoteAddr()).thenReturn("203.0.113.7");
        when(request.getHeader("User-Agent")).thenReturn("test-browser");
        ViewCountService service = new ViewCountService(redis, Duration.ofMinutes(30));

        assertThat(service.shouldCount("info", "20", 9L, null, request)).isTrue();
        assertThat(service.shouldCount("info", "20", 9L, null, request)).isFalse();
    }
}
