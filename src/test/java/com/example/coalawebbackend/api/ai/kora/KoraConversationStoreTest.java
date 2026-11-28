package com.example.coalawebbackend.api.ai.kora;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.common.exception.CustomException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ValueOperations;
import org.springframework.data.redis.core.script.RedisScript;

@SuppressWarnings("unchecked")
class KoraConversationStoreTest {
    private final StringRedisTemplate redis = mock(StringRedisTemplate.class);
    private final ValueOperations<String, String> values = mock(ValueOperations.class);
    private final KoraConversationStore store = new KoraConversationStore(redis);

    @Test
    void existingLeaseRejectsConcurrentRequest() {
        when(redis.opsForValue()).thenReturn(values);
        when(values.setIfAbsent(eq("kora:{7}:lock"), anyString(), any(Duration.class))).thenReturn(false);
        assertThatThrownBy(() -> store.acquire(7L)).isInstanceOf(CustomException.class);
    }

    @Test
    void historyIsBoundedToSixTurnsAndWrittenOnlyWithLeaseToken() throws Exception {
        List<KoraDtos.Message> messages = new ArrayList<>();
        for (int i = 0; i < 14; i++) {
            messages.add(new KoraDtos.Message(i % 2 == 0 ? "user" : "assistant", "message-" + i, List.of(), List.of()));
        }
        when(redis.execute(any(RedisScript.class), eq(List.of("kora:{7}:lock", "kora:{7}:history")),
                eq("lease"), anyString(), eq("604800"))).thenReturn(1L);
        store.save(7L, "lease", messages);
        ArgumentCaptor<String> json = ArgumentCaptor.forClass(String.class);
        verify(redis).execute(any(RedisScript.class), eq(List.of("kora:{7}:lock", "kora:{7}:history")),
                eq("lease"), json.capture(), eq("604800"));
        KoraDtos.Conversation saved = new ObjectMapper().readValue(json.getValue(), KoraDtos.Conversation.class);
        assertThat(saved.messages()).hasSize(12);
        assertThat(saved.messages().getFirst().content()).isEqualTo("message-2");
        assertThat(saved.messages().getLast().content()).isEqualTo("message-13");
    }

    @Test
    void expiredLeaseCannotOverwriteNewerConversation() {
        when(redis.execute(any(RedisScript.class), any(List.class), eq("old-lease"), anyString(), eq("604800"))).thenReturn(0L);
        assertThatThrownBy(() -> store.save(7L, "old-lease", List.of()))
                .isInstanceOf(IllegalStateException.class).hasMessageContaining("lease expired");
    }

    @Test
    void readsOnlyRequestedUsersKey() {
        when(redis.opsForValue()).thenReturn(values);
        assertThat(store.read(8L)).isEmpty();
        verify(values).get("kora:{8}:history");
    }
}
