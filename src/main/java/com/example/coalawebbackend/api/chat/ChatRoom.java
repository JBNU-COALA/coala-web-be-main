package com.example.coalawebbackend.api.chat;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "chat_rooms")
@Getter
@NoArgsConstructor(access = lombok.AccessLevel.PROTECTED)
public class ChatRoom {
    public enum Kind { DIRECT, GROUP }

    @Id
    @Column(length = 36)
    private String id;
    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private Kind kind;
    @Column(length = 100)
    private String name;
    @Column(unique = true, length = 64)
    private String directKey;
    @Column(nullable = false)
    private Long ownerId;
    @Column(nullable = false)
    private long lastSequence;
    @Column(nullable = false)
    private Instant updatedAt;

    public ChatRoom(Kind kind, String name, String directKey, Long ownerId) {
        this.id = UUID.randomUUID().toString();
        this.kind = kind;
        this.name = name;
        this.directKey = directKey;
        this.ownerId = ownerId;
        this.updatedAt = Instant.now();
    }

    public long nextSequence() {
        this.updatedAt = Instant.now();
        return ++lastSequence;
    }

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "image_attachment_id")
    private com.example.coalawebbackend.domain.attachment.entity.Attachment image;

    public void changeImage(com.example.coalawebbackend.domain.attachment.entity.Attachment image) {
        this.image = image; this.updatedAt = Instant.now();
    }

    public void transferOwnership(Long ownerId) { this.ownerId = ownerId; }
}
