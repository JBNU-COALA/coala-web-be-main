package com.example.coalawebbackend.api.chat;

import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.domain.user.service.SignupConsentService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.annotation.PreDestroy;
import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.*;
import org.springframework.web.socket.handler.ConcurrentWebSocketSessionDecorator;
import org.springframework.web.socket.handler.TextWebSocketHandler;

@Component
@RequiredArgsConstructor
@Slf4j
public class ChatWebSocketHandler extends TextWebSocketHandler {
    private final ChatService service;
    private final JwtTokenProvider tokens;
    private final LogoutTokenStore logoutTokens;
    private final ChatPresence presence;
    private final SignupConsentService consents;
    private final ApplicationEventPublisher events;
    private final ObjectMapper mapper = new ObjectMapper();
    private final Map<String, Connection> connections = new ConcurrentHashMap<>();

    private static final class Connection {
        final WebSocketSession session;
        final String presenceId = UUID.randomUUID().toString();
        final long openedAt = System.currentTimeMillis();
        volatile long lastSeen = openedAt;
        volatile Long userId;
        volatile String token;
        String typingRoom;
        long typingSequence;
        long lastTypingPublished;

        Connection(WebSocketSession session) {
            this.session = new ConcurrentWebSocketSessionDecorator(session, 5000, 65536);
        }
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws Exception {
        if (connections.size() >= 10000) {
            session.close(CloseStatus.SERVICE_OVERLOAD);
            return;
        }
        session.setTextMessageSizeLimit(32768);
        connections.put(session.getId(), new Connection(session));
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) {
        Connection connection = connections.get(session.getId());
        if (connection == null) return;
        try {
            JsonNode body = mapper.readTree(message.getPayload());
            String type = body.path("type").asText();
            if (connection.userId == null) {
                if (!"auth".equals(type) || System.currentTimeMillis() - connection.openedAt > 10000) {
                    close(connection, CloseStatus.POLICY_VIOLATION);
                    return;
                }
                String token = body.path("accessToken").asText();
                if (!validToken(token)) {
                    close(connection, CloseStatus.POLICY_VIOLATION);
                    return;
                }
                Long userId = Long.valueOf(tokens.getSubject(token));
                service.requireUser(userId);
                connection.token = token;
                connection.userId = userId;
                presence.touch(userId, connection.presenceId);
                send(connection, Map.of("type", "ready", "userId", userId));
                return;
            }
            if (!authorized(connection)) return;
            if ("ping".equals(type)) {
                connection.lastSeen = System.currentTimeMillis();
                presence.touch(connection.userId, connection.presenceId);
                send(connection, Map.of("type", "pong"));
            } else if ("send".equals(type)) {
                String roomId = body.path("roomId").asText();
                var request = new ChatDtos.SendRequest(UUID.fromString(body.path("clientMessageId").asText()),
                        body.path("content").asText(), imageIds(body.path("attachmentIds")));
                var saved = service.send(connection.userId, roomId, request);
                stopTyping(connection, roomId);
                send(connection, Map.of("type", "sent", "roomId", roomId,
                        "clientMessageId", saved.clientMessageId(), "sequence", saved.sequence(), "id", saved.id()));
            } else if ("typing".equals(type)) {
                if (!body.path("typing").isBoolean()) throw new IllegalArgumentException("typing must be boolean");
                String roomId = body.path("roomId").asText();
                UUID.fromString(roomId);
                updateTyping(connection, roomId, body.path("typing").booleanValue());
            } else {
                send(connection, Map.of("type", "error", "code", "INVALID_COMMAND"));
            }
        } catch (CustomException e) {
            send(connection, Map.of("type", "error", "code", e.getErrorCode().toString()));
        } catch (IllegalArgumentException | IOException e) {
            send(connection, Map.of("type", "error", "code", "INVALID_COMMAND"));
        } catch (Exception e) {
            log.warn("Chat socket operation failed ({})", e.getClass().getSimpleName());
            close(connection, CloseStatus.SERVER_ERROR);
        }
    }

    private List<Long> imageIds(JsonNode node) {
        if (node.isMissingNode() || node.isNull()) return List.of();
        if (!node.isArray() || node.size() > 5) throw new IllegalArgumentException("Invalid attachmentIds");
        var result = new java.util.ArrayList<Long>();
        for (JsonNode id : node) {
            if (!id.isIntegralNumber() || !id.canConvertToLong() || id.longValue() <= 0)
                throw new IllegalArgumentException("Invalid attachment ID");
            result.add(id.longValue());
        }
        return result;
    }

    public void roomChanged(String roomId, List<Long> memberIds) {
        for (Connection connection : connections.values()) {
            if (connection.userId != null && memberIds.contains(connection.userId) && authorized(connection)) {
                // No message content on the bus/socket. HTTP sync rechecks current room membership.
                send(connection, Map.of("type", "room.updated", "roomId", roomId));
            }
        }
    }

    private void updateTyping(Connection connection, String roomId, boolean typing) {
        synchronized (connection) {
            long now = System.currentTimeMillis();
            if (typing && roomId.equals(connection.typingRoom) && now - connection.lastTypingPublished < 1500) return;
            service.participants(connection.userId, roomId);
            if (!typing) {
                stopTyping(connection, roomId);
                return;
            }
            if (connection.typingRoom != null && !roomId.equals(connection.typingRoom)) {
                stopTyping(connection, connection.typingRoom);
            }
            connection.typingRoom = roomId;
            connection.lastTypingPublished = now;
            events.publishEvent(new ChatTyping(roomId, connection.userId, connection.presenceId, ++connection.typingSequence, true));
        }
    }

    private void stopTyping(Connection connection, String roomId) {
        synchronized (connection) {
            if (roomId == null || !roomId.equals(connection.typingRoom)) return;
            connection.typingRoom = null;
            events.publishEvent(new ChatTyping(roomId, connection.userId, connection.presenceId, ++connection.typingSequence, false));
        }
    }

    public void typingChanged(ChatTyping event, List<Long> memberIds) {
        if (!memberIds.contains(event.userId())) return;
        for (Connection connection : connections.values()) {
            if (connection.userId != null && !connection.userId.equals(event.userId())
                    && memberIds.contains(connection.userId) && authorized(connection)) {
                send(connection, Map.of("type", "typing", "roomId", event.roomId(), "userId", event.userId(),
                        "connectionId", event.connectionId(), "sequence", event.sequence(),
                        "typing", event.typing(), "ttlMillis", ChatTyping.TTL_MILLIS));
            }
        }
    }

    @Scheduled(fixedDelay = 5000)
    public void expireConnections() {
        long now = System.currentTimeMillis();
        for (Connection connection : connections.values()) {
            if ((connection.userId == null && now - connection.openedAt > 10000)
                    || now - connection.lastSeen > 60000) close(connection, CloseStatus.POLICY_VIOLATION);
            else if (connection.userId != null) authorized(connection);
        }
    }

    private boolean validToken(String token) {
        return token != null && !token.isBlank() && tokens.isAccessToken(token) && !logoutTokens.isBlacklisted(token)
                && (!"true".equals(tokens.getClaimAsString(token, "consentRequired"))
                    || consents.hasRequiredConsent(Long.valueOf(tokens.getSubject(token))));
    }

    private boolean authorized(Connection connection) {
        try {
            if (validToken(connection.token)) return true;
        } catch (Exception e) {
            // Redis failure must not bypass logout checks.
        }
        close(connection, CloseStatus.POLICY_VIOLATION);
        return false;
    }

    private void send(Connection connection, Object body) {
        try {
            connection.session.sendMessage(new TextMessage(mapper.writeValueAsString(body)));
        } catch (Exception e) {
            close(connection, CloseStatus.SERVER_ERROR);
        }
    }

    private void close(Connection connection, CloseStatus status) {
        remove(connection);
        try { connection.session.close(status); } catch (IOException ignored) { }
    }

    private void remove(Connection connection) {
        if (!connections.remove(connection.session.getId(), connection)) return;
        stopTyping(connection, connection.typingRoom);
        if (connection.userId != null) {
            try { presence.remove(connection.userId, connection.presenceId); }
            catch (Exception e) { log.debug("Chat presence will expire by TTL"); }
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        Connection connection = connections.get(session.getId());
        if (connection != null) remove(connection);
    }

    @Override
    public void handleTransportError(WebSocketSession session, Throwable exception) {
        Connection connection = connections.get(session.getId());
        if (connection != null) close(connection, CloseStatus.SERVER_ERROR);
    }

    @PreDestroy
    public void shutdown() {
        connections.values().forEach(c -> close(c, CloseStatus.GOING_AWAY));
    }
}
