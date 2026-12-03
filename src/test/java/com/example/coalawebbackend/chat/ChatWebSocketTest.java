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
    org.springframework.context.ApplicationEventPublisher events;

    @BeforeEach void setup() {
        service = mock(ChatService.class);
        presence = mock(ChatPresence.class);
        blacklist = mock(LogoutTokenStore.class);
        tokens = new JwtTokenProvider("chat-socket-unit-test-only-secret", 60000, 120000);
        events = mock(org.springframework.context.ApplicationEventPublisher.class);
        handler = new ChatWebSocketHandler(service, tokens, blacklist, presence,
                mock(com.example.coalawebbackend.domain.user.service.SignupConsentService.class), events);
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

    @Test void refreshTokensCannotAuthenticateWebSockets() throws Exception {
        var socket = socket();
        String refresh = tokens.generateTokenInfo("1", Map.of("role", "ROLE_USER")).refreshToken();
        authenticate(socket, refresh);
        verify(socket).close(CloseStatus.POLICY_VIOLATION);
        verifyNoInteractions(service, presence);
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

    @Test void imageSendAcceptsIdsAndRejectsMalformedIdsBeforeCallingService() throws Exception {
        var socket = socket(); authenticate(socket, token);
        String room = UUID.randomUUID().toString(); UUID requestId = UUID.randomUUID();
        when(service.send(eq(1L), eq(room), any())).thenReturn(new ChatDtos.Message(
                7L, room, 3, 1L, requestId.toString(), "", java.time.Instant.now()));
        String command = "{\"type\":\"send\",\"roomId\":\"" + room + "\",\"clientMessageId\":\"" + requestId + "\",\"attachmentIds\":[11,12]}";
        handler.handleMessage(socket, new TextMessage(command));
        verify(service).send(1L, room, new ChatDtos.SendRequest(requestId, "", List.of(11L, 12L)));
        clearInvocations(service, socket);
        handler.handleMessage(socket, new TextMessage(command.replace("[11,12]", "[\"11\"]")));
        verify(service, never()).send(anyLong(), anyString(), any());
        var frame = ArgumentCaptor.forClass(WebSocketMessage.class);
        verify(socket).sendMessage(frame.capture());
        assertThat(frame.getValue().getPayload().toString()).contains("INVALID_COMMAND");
    }

    @Test void redisFailureClosesSocketRatherThanBypassingLogoutCheck() throws Exception {
        var socket = socket();
        authenticate(socket, token);
        when(blacklist.isBlacklisted(token)).thenThrow(new IllegalStateException("unavailable"));
        handler.roomChanged(UUID.randomUUID().toString(), List.of(1L));
        verify(socket).close(CloseStatus.POLICY_VIOLATION);
    }

    @Test void typingAuthenticatesTheSenderThrottlesStartsAndStopsOnDisconnect() throws Exception {
        var socket = socket();
        authenticate(socket, token);
        String room = UUID.randomUUID().toString();
        String command = "{\"type\":\"typing\",\"roomId\":\"" + room + "\",\"typing\":true,\"userId\":999,\"draft\":\"private\"}";
        handler.handleMessage(socket, new TextMessage(command));
        handler.handleMessage(socket, new TextMessage(command));
        var event = ArgumentCaptor.forClass(ChatTyping.class);
        verify(events).publishEvent(event.capture());
        assertThat(event.getValue().userId()).isEqualTo(1L);
        assertThat(event.getValue().roomId()).isEqualTo(room);
        assertThat(event.getValue().typing()).isTrue();
        verify(service).participants(1L, room);
        handler.afterConnectionClosed(socket, CloseStatus.NORMAL);
        verify(events, times(2)).publishEvent(event.capture());
        var stop = event.getValue();
        assertThat(stop.typing()).isFalse();
        assertThat(stop.sequence()).isEqualTo(2);
    }

    @Test void nonMembersCannotPublishTypingAndOnlyOtherMembersReceiveIt() throws Exception {
        String room = UUID.randomUUID().toString();
        var sender = socket();
        var recipient = socket();
        var outsider = socket();
        authenticate(sender, token);
        authenticate(recipient, tokens.createToken("2", Map.of(), 60000));
        authenticate(outsider, tokens.createToken("3", Map.of(), 60000));
        doThrow(new com.example.coalawebbackend.common.exception.CustomException(
                com.example.coalawebbackend.common.enums.ErrorCode.ACCESS_DENIED)).when(service).participants(3L, room);
        handler.handleMessage(outsider, new TextMessage("{\"type\":\"typing\",\"roomId\":\"" + room + "\",\"typing\":true}"));
        verifyNoInteractions(events);
        clearInvocations(sender, recipient, outsider);
        handler.typingChanged(new ChatTyping(room, 1L, UUID.randomUUID().toString(), 1, true), List.of(1L, 2L));
        verify(sender, never()).sendMessage(any());
        verify(outsider, never()).sendMessage(any());
        var frame = ArgumentCaptor.forClass(WebSocketMessage.class);
        verify(recipient).sendMessage(frame.capture());
        assertThat(frame.getValue().getPayload().toString()).contains("\"type\":\"typing\"", "\"ttlMillis\":5000");
        clearInvocations(recipient);
        handler.typingChanged(new ChatTyping(room, 1L, UUID.randomUUID().toString(), 2, true), List.of(2L));
        verify(recipient, never()).sendMessage(any());
    }

    @Test void typingRejectsUnauthenticatedAndMalformedCommands() throws Exception {
        var anonymous = socket();
        handler.handleMessage(anonymous, new TextMessage("{\"type\":\"typing\",\"typing\":true}"));
        verify(anonymous).close(CloseStatus.POLICY_VIOLATION);
        var socket = socket();
        authenticate(socket, token);
        handler.handleMessage(socket, new TextMessage("{\"type\":\"typing\",\"roomId\":\"bad\",\"typing\":\"true\"}"));
        verifyNoInteractions(events);
    }
}
