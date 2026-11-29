package com.example.coalawebbackend.chat;

import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.chat.ChatChanged;
import com.example.coalawebbackend.api.chat.ChatEventBridge;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.transaction.TestTransaction;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@Transactional
class ChatCommitTest {
    @Autowired ApplicationEventPublisher events;
    @MockitoBean StringRedisTemplate redis;

    @Test void roomHintsArePublishedOnlyAfterSuccessfulCommit() {
        String room = UUID.randomUUID().toString();
        events.publishEvent(new ChatChanged(room));
        verify(redis, never()).convertAndSend(anyString(), any());
        TestTransaction.flagForCommit();
        TestTransaction.end();
        verify(redis).convertAndSend(ChatEventBridge.CHANNEL, room);
    }

    @Test void rolledBackChangesNeverReachTheBus() {
        events.publishEvent(new ChatChanged(UUID.randomUUID().toString()));
        TestTransaction.flagForRollback();
        TestTransaction.end();
        verify(redis, never()).convertAndSend(anyString(), any());
    }
}
