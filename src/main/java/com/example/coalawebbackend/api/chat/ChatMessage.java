package com.example.coalawebbackend.api.chat;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "chat_messages", uniqueConstraints = {
        @UniqueConstraint(columnNames = {"room_id", "sequence"}),
        @UniqueConstraint(columnNames = {"room_id", "sender_id", "client_message_id"})
})
@Getter
@NoArgsConstructor(access = lombok.AccessLevel.PROTECTED)
public class ChatMessage {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 36)
    private String roomId;
    @Column(nullable = false)
    private long sequence;
    @Column(nullable = false)
    private Long senderId;
    @Column(nullable = false, length = 36)
    private String clientMessageId;
    @Column(nullable = false, length = 4000)
    private String content;
    @Column(nullable = false)
    private Instant sentAt;

    public ChatMessage(String roomId, long sequence, Long senderId, String clientMessageId, String content) {
        this.roomId = roomId;
        this.sequence = sequence;
        this.senderId = senderId;
        this.clientMessageId = clientMessageId;
        this.content = content;
        this.sentAt = Instant.now();
    }
}
