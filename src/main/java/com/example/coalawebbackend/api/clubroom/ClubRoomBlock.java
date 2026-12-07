package com.example.coalawebbackend.api.clubroom;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;

/** An administrator-defined period (closure, event, cleaning) in which the room cannot be reserved. */
@Entity
@Table(name = "club_room_blocks", indexes = @Index(name = "idx_club_room_blocks_room_time", columnList = "room_id, start_at"))
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class ClubRoomBlock {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "room_id", nullable = false, updatable = false)
    private ClubRoom room;
    @Column(nullable = false, updatable = false)
    private Instant startAt;
    @Column(nullable = false, updatable = false)
    private Instant endAt;
    @Column(nullable = false, length = 100, updatable = false)
    private String reason;
    @Column(nullable = false, updatable = false)
    private Long createdBy;
    @Column(nullable = false, updatable = false)
    private Instant createdAt;

    public ClubRoomBlock(ClubRoom room, Instant startAt, Instant endAt, String reason, Long createdBy, Instant now) {
        this.room = room;
        this.startAt = startAt;
        this.endAt = endAt;
        this.reason = reason.strip();
        this.createdBy = createdBy;
        this.createdAt = now;
    }
}
