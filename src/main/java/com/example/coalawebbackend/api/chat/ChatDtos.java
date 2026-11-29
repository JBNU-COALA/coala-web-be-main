package com.example.coalawebbackend.api.chat;

import jakarta.validation.constraints.*;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

public final class ChatDtos {
    private ChatDtos() {}

    public record DirectRequest(@NotNull @Positive Long userId) {}
    public record GroupRequest(@NotBlank @Size(max = 100) String name,
                               @NotEmpty @Size(max = 99) List<@NotNull @Positive Long> userIds) {}
    public record InviteRequest(@NotEmpty @Size(max = 99) List<@NotNull @Positive Long> userIds) {}
    public record SendRequest(@NotNull UUID clientMessageId, @NotBlank @Size(max = 4000) String content) {}
    public record ReadRequest(@PositiveOrZero long sequence) {}
    public record Member(Long userId, String name, String nickname, long lastReadSequence) {}
    public record Message(Long id, String roomId, long sequence, Long senderId,
                          String clientMessageId, String content, Instant sentAt) {
        static Message from(ChatMessage m) {
            return new Message(m.getId(), m.getRoomId(), m.getSequence(), m.getSenderId(),
                    m.getClientMessageId(), m.getContent(), m.getSentAt());
        }
    }
    public record Room(String id, ChatRoom.Kind kind, String name, Long ownerId, List<Member> members,
                       long lastSequence, long lastReadSequence, long unreadCount, Message lastMessage) {}
    public record Rooms(List<Room> items, boolean hasNext) {}
    public record Messages(List<Message> items, boolean hasMore) {}
}
