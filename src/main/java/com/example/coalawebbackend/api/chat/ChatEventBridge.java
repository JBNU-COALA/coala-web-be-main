package com.example.coalawebbackend.api.chat;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.event.EventListener;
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
    public static final String TYPING_CHANNEL = "chat:typing:v1";
    private final StringRedisTemplate redis;
    private final ChatService service;
    private final ChatWebSocketHandler sockets;
    private final ObjectMapper mapper = new ObjectMapper();

    @EventListener
    public void publishTyping(ChatTyping event) {
        try {
            redis.convertAndSend(TYPING_CHANNEL, mapper.writeValueAsString(event));
        } catch (Exception e) {
            log.debug("Typing hint was dropped; client TTL will clear it");
        }
    }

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
            if (Arrays.equals(message.getChannel(), TYPING_CHANNEL.getBytes(StandardCharsets.UTF_8))) {
                ChatTyping event = mapper.readValue(message.getBody(), ChatTyping.class);
                UUID.fromString(event.roomId());
                UUID.fromString(event.connectionId());
                if (event.userId() == null || event.userId() <= 0 || event.sequence() <= 0) return;
                sockets.typingChanged(event, service.memberIds(event.roomId()));
                return;
            }
            String roomId = new String(message.getBody(), StandardCharsets.UTF_8);
            UUID.fromString(roomId);
            sockets.roomChanged(roomId, service.memberIds(roomId));
        } catch (Exception e) {
            log.warn("Chat notification delivery failed ({})", e.getClass().getSimpleName());
        }
    }
}
