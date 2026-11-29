package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.chat.*;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.core.StringRedisTemplate;

class ChatEventBridgeTest {
    @Test void busDeliveryUsesCurrentMembershipAndDoesNotRepublish() {
        var redis = mock(StringRedisTemplate.class);
        var service = mock(ChatService.class);
        var sockets = mock(ChatWebSocketHandler.class);
        var bridge = new ChatEventBridge(redis, service, sockets);
        String room = UUID.randomUUID().toString();
        when(service.memberIds(room)).thenReturn(List.of(1L, 2L));
        Message message = mock(Message.class);
        when(message.getBody()).thenReturn(room.getBytes(StandardCharsets.UTF_8));
        bridge.onMessage(message, null);
        verify(sockets).roomChanged(room, List.of(1L, 2L));
        verifyNoInteractions(redis);
    }

    @Test void unavailablePubSubDoesNotTurnCommittedSendIntoFailure() {
        var redis = mock(StringRedisTemplate.class);
        var bridge = new ChatEventBridge(redis, mock(ChatService.class), mock(ChatWebSocketHandler.class));
        String room = UUID.randomUUID().toString();
        when(redis.convertAndSend(ChatEventBridge.CHANNEL, room)).thenThrow(new IllegalStateException("offline"));
        assertThatCode(() -> bridge.publish(new ChatChanged(room))).doesNotThrowAnyException();
    }
}
