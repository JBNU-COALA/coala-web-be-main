package com.example.coalawebbackend.api.chat;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "chat_members", uniqueConstraints = @UniqueConstraint(columnNames = {"room_id", "user_id"}))
@Getter
@NoArgsConstructor(access = lombok.AccessLevel.PROTECTED)
public class ChatMember {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 36)
    private String roomId;
    @Column(nullable = false)
    private Long userId;
    @Column(nullable = false)
    private long joinedSequence;
    @Column(nullable = false)
    private long lastReadSequence;

    public ChatMember(String roomId, Long userId, long joinedSequence) {
        this.roomId = roomId;
        this.userId = userId;
        this.joinedSequence = joinedSequence;
        this.lastReadSequence = joinedSequence;
    }

    public void markRead(long sequence) { lastReadSequence = Math.max(lastReadSequence, sequence); }
}
