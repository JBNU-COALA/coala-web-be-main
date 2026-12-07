package com.example.coalawebbackend.api.clubroom;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.Instant;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "club_room_reservations", indexes = {
        @Index(name = "idx_club_room_reservations_room_time", columnList = "room_id, start_at"),
        @Index(name = "idx_club_room_reservations_user_time", columnList = "user_id, start_at")
})
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class ClubRoomReservation {
    public enum Status { CONFIRMED, CANCELLED }

    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "room_id", nullable = false, updatable = false)
    private ClubRoom room;
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "user_id", nullable = false, updatable = false)
    private User user;
    @Column(nullable = false, updatable = false)
    private Instant startAt;
    @Column(nullable = false, updatable = false)
    private Instant endAt;
    @Column(nullable = false, updatable = false)
    private int headcount;
    @Column(nullable = false, length = 100, updatable = false)
    private String purpose;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 20)
    private Status status;
    private Instant cancelledAt;
    private Long cancelledBy;
    @Column(nullable = false)
    private boolean cancelledByAdmin;
    @Column(length = 200)
    private String cancelReason;
    @Column(nullable = false, updatable = false)
    private Instant createdAt;
    @Version
    private long version;

    public ClubRoomReservation(ClubRoom room, User user, Instant startAt, Instant endAt, int headcount, String purpose, Instant now) {
        this.room = room;
        this.user = user;
        this.startAt = startAt;
        this.endAt = endAt;
        this.headcount = headcount;
        this.purpose = purpose.strip();
        this.status = Status.CONFIRMED;
        this.createdAt = now;
    }

    public boolean isActive() {
        return status == Status.CONFIRMED;
    }

    public void cancel(Long actorId, boolean byAdmin, String reason, Instant now) {
        this.status = Status.CANCELLED;
        this.cancelledAt = now;
        this.cancelledBy = actorId;
        this.cancelledByAdmin = byAdmin;
        this.cancelReason = reason == null || reason.isBlank() ? null : reason.strip();
    }
}
