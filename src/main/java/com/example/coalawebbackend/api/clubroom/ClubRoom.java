package com.example.coalawebbackend.api.clubroom;

import jakarta.persistence.*;
import java.time.Instant;
import java.time.LocalTime;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;

/** A bookable room together with its reservation policy. Times are Asia/Seoul wall-clock times. */
@Entity
@Table(name = "club_rooms")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class ClubRoom {
    public static final int SLOT_MINUTES = 30;

    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, length = 50)
    private String name;
    @Column(length = 100)
    private String location;
    @Column(nullable = false)
    private int capacity;
    @Column(nullable = false)
    private LocalTime openTime;
    @Column(nullable = false)
    private LocalTime closeTime;
    @Column(nullable = false)
    private int maxDurationMinutes;
    @Column(nullable = false)
    private int bookingWindowDays;
    @Column(nullable = false)
    private int cancelDeadlineMinutes;
    @Column(nullable = false)
    private int maxActiveReservations;
    @Column(nullable = false)
    private boolean active;
    @Column(nullable = false)
    private Instant updatedAt;
    @Version
    private long version;

    public ClubRoom(String name, String location, int capacity, LocalTime openTime, LocalTime closeTime) {
        this.name = name;
        this.location = location;
        this.capacity = capacity;
        this.openTime = openTime;
        this.closeTime = closeTime;
        this.maxDurationMinutes = 180;
        this.bookingWindowDays = 14;
        this.cancelDeadlineMinutes = 0;
        this.maxActiveReservations = 3;
        this.active = true;
        this.updatedAt = Instant.now();
    }

    public void update(ClubRoomDtos.UpdateRoom request, Instant now) {
        this.name = request.name().strip();
        this.location = request.location() == null || request.location().isBlank() ? null : request.location().strip();
        this.capacity = request.capacity();
        this.openTime = request.openTime();
        this.closeTime = request.closeTime();
        this.maxDurationMinutes = request.maxDurationMinutes();
        this.bookingWindowDays = request.bookingWindowDays();
        this.cancelDeadlineMinutes = request.cancelDeadlineMinutes();
        this.maxActiveReservations = request.maxActiveReservations();
        this.updatedAt = now;
    }
}
