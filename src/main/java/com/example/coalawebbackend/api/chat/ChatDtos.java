package com.example.coalawebbackend.api.chat;

import com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse;
import jakarta.validation.constraints.*;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

public final class ChatDtos {
    private ChatDtos() {}

    public record DirectRequest(@NotNull @Positive Long userId) {}
    public record GroupRequest(@NotBlank @Size(max = 100) String name,
                               @NotEmpty @Size(max = 99) List<@NotNull @Positive Long> userIds, @Positive Long imageAttachmentId) {
        public GroupRequest(String name, List<Long> userIds) { this(name, userIds, null); }
    }
    public record InviteRequest(@NotEmpty @Size(max = 99) List<@NotNull @Positive Long> userIds) {}
    public record RoomImageRequest(@Positive Long imageAttachmentId) {}
    public record SendRequest(@NotNull UUID clientMessageId, @Size(max = 4000) String content,
                              @Size(max = 5) List<@NotNull @Positive Long> attachmentIds) {
        public SendRequest(UUID clientMessageId, String content) { this(clientMessageId, content, List.of()); }
    }
    public record ReadRequest(@PositiveOrZero long sequence) {}
    public record Member(Long userId, String name, String nickname, long lastReadSequence) {}
    public record Message(Long id, String roomId, long sequence, Long senderId,
                          String clientMessageId, String content, Instant sentAt, List<AttachmentUploadResponse> attachments) {
        public Message(Long id, String roomId, long sequence, Long senderId, String clientMessageId, String content, Instant sentAt) {
            this(id, roomId, sequence, senderId, clientMessageId, content, sentAt, List.of());
        }
        static Message from(ChatMessage m) {
            return new Message(m.getId(), m.getRoomId(), m.getSequence(), m.getSenderId(),
                    m.getClientMessageId(), m.getContent(), m.getSentAt(),
                    m.getAttachments().stream().map(AttachmentUploadResponse::from).toList());
        }
    }
    public record Room(String id, ChatRoom.Kind kind, String name, Long ownerId, List<Member> members,
                       long lastSequence, long lastReadSequence, long unreadCount, Message lastMessage, AttachmentUploadResponse image) {}
    public record Rooms(List<Room> items, boolean hasNext) {}
    public record Messages(List<Message> items, boolean hasMore) {}
}
