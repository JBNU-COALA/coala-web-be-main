package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.chat.*;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.web.socket.*;

class ChatWebSocketTest {
    ChatService service;
    ChatPresence presence;
    LogoutTokenStore blacklist;
    JwtTokenProvider tokens;
    ChatWebSocketHandler handler;
    String token;

    @BeforeEach void setup() {
        service = mock(ChatService.class);
        presence = mock(ChatPresence.class);
        blacklist = mock(LogoutTokenStore.class);
        tokens = new JwtTokenProvider("chat-socket-unit-test-only-secret", 60000, 120000);
        handler = new ChatWebSocketHandler(service, tokens, blacklist, presence,
                mock(com.example.coalawebbackend.domain.user.service.SignupConsentService.class));
        token = tokens.createToken("1", Map.of("role", "ROLE_USER"), 60000);
    }

    WebSocketSession socket() throws Exception {
        WebSocketSession socket = mock(WebSocketSession.class);
        when(socket.getId()).thenReturn(UUID.randomUUID().toString());
        when(socket.isOpen()).thenReturn(true);
        handler.afterConnectionEstablished(socket);
        return socket;
    }

    void authenticate(WebSocketSession socket, String jwt) throws Exception {
        handler.handleMessage(socket, new TextMessage("{\"type\":\"auth\",\"accessToken\":\"" + jwt + "\"}"));
    }

    @Test void unauthenticatedConnectionsCannotSendOrReceiveRoomEvents() throws Exception {
        var socket = socket();
        handler.roomChanged(UUID.randomUUID().toString(), List.of(1L));
        verify(socket, never()).sendMessage(any());
        handler.handleMessage(socket, new TextMessage("{\"type\":\"send\",\"content\":\"intrusion\"}"));
        verify(socket).close(CloseStatus.POLICY_VIOLATION);
        verifyNoInteractions(service);
    }

    @Test void revokedExpiredAndMalformedTokensAreRejectedBeforePresenceRegistration() throws Exception {
        when(blacklist.isBlacklisted(token)).thenReturn(true);
        var revoked = socket();
        authenticate(revoked, token);
        verify(revoked).close(CloseStatus.POLICY_VIOLATION);
        var expired = socket();
        authenticate(expired, tokens.createToken("1", Map.of(), -1000));
        verify(expired).close(CloseStatus.POLICY_VIOLATION);
        var malformed = socket();
        authenticate(malformed, "invalid");
        verify(malformed).close(CloseStatus.POLICY_VIOLATION);
        verifyNoInteractions(presence);
    }

    @Test void allDevicesReceiveHintsButOtherUsersDoNotAndLogoutClosesExistingSockets() throws Exception {
        var first = socket();
        var second = socket();
        var outsider = socket();
        authenticate(first, token);
        authenticate(second, token);
        authenticate(outsider, tokens.createToken("2", Map.of(), 60000));
        clearInvocations(first, second, outsider);
        String room = UUID.randomUUID().toString();
        handler.roomChanged(room, List.of(1L));
        var frame = ArgumentCaptor.forClass(WebSocketMessage.class);
        verify(first).sendMessage(frame.capture());
        assertThat(frame.getValue().getPayload().toString()).contains("room.updated", room);
        verify(second).sendMessage(any(TextMessage.class));
        verify(outsider, never()).sendMessage(any());
        when(blacklist.isBlacklisted(token)).thenReturn(true);
        handler.expireConnections();
        verify(first).close(CloseStatus.POLICY_VIOLATION);
        verify(second).close(CloseStatus.POLICY_VIOLATION);
        verify(presence, times(2)).remove(eq(1L), anyString());
        verify(outsider, never()).close(any());
    }

    @Test void sendUsesAuthenticatedIdentityAndAcknowledgesCommittedMessage() throws Exception {
        var socket = socket();
        authenticate(socket, token);
        String room = UUID.randomUUID().toString();
        UUID requestId = UUID.randomUUID();
        when(service.send(eq(1L), eq(room), any())).thenReturn(new ChatDtos.Message(
                7L, room, 3, 1L, requestId.toString(), "hello", java.time.Instant.now()));
        clearInvocations(socket);
        handler.handleMessage(socket, new TextMessage("{\"type\":\"send\",\"roomId\":\"" + room
                + "\",\"clientMessageId\":\"" + requestId + "\",\"senderId\":999,\"content\":\"hello\"}"));
        verify(service).send(1L, room, new ChatDtos.SendRequest(requestId, "hello"));
        var frame = ArgumentCaptor.forClass(WebSocketMessage.class);
        verify(socket).sendMessage(frame.capture());
        assertThat(frame.getValue().getPayload().toString()).contains("sent", requestId.toString(), "\"sequence\":3");
    }

    @Test void redisFailureClosesSocketRatherThanBypassingLogoutCheck() throws Exception {
        var socket = socket();
        authenticate(socket, token);
        when(blacklist.isBlacklisted(token)).thenThrow(new IllegalStateException("unavailable"));
        handler.roomChanged(UUID.randomUUID().toString(), List.of(1L));
        verify(socket).close(CloseStatus.POLICY_VIOLATION);
    }
}
