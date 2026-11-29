package com.example.coalawebbackend.api.chat;

import java.nio.charset.StandardCharsets;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.connection.MessageListener;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;

@Component
@RequiredArgsConstructor
@Slf4j
public class ChatEventBridge implements MessageListener {
    public static final String CHANNEL = "chat:room-updated:v1";
    private final StringRedisTemplate redis;
    private final ChatService service;
    private final ChatWebSocketHandler sockets;

    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void publish(ChatChanged event) {
        try {
            redis.convertAndSend(CHANNEL, event.roomId());
        } catch (Exception e) {
            // A committed message stays successful; clients reconcile from DB on reconnect/periodic sync.
            log.warn("Chat notification publish failed for room {}; history remains available", event.roomId());
        }
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        try {
            String roomId = new String(message.getBody(), StandardCharsets.UTF_8);
            UUID.fromString(roomId);
            sockets.roomChanged(roomId, service.memberIds(roomId));
        } catch (Exception e) {
            log.warn("Chat notification delivery failed ({})", e.getClass().getSimpleName());
        }
    }
}
