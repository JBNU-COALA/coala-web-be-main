package com.example.coalawebbackend.api.clubroom;

import com.fasterxml.jackson.annotation.JsonInclude;
import jakarta.validation.constraints.*;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;

public final class ClubRoomDtos {
    private ClubRoomDtos() {}

    public enum Scope { UPCOMING, PAST }

    /** Room information and the policy the server enforces. All times are Asia/Seoul. */
    public record Room(Long id, String name, String location, int capacity, String openTime, String closeTime,
                       int slotMinutes, int maxDurationMinutes, int bookingWindowDays, int cancelDeadlineMinutes,
                       int maxActiveReservations, String timeZone, String approval, long version) {}

    public record UpdateRoom(@NotBlank @Size(max = 50) String name, @Size(max = 100) String location,
                             @NotNull @Min(1) @Max(200) Integer capacity,
                             @NotNull LocalTime openTime, @NotNull LocalTime closeTime,
                             @NotNull @Min(30) @Max(720) Integer maxDurationMinutes,
                             @NotNull @Min(1) @Max(90) Integer bookingWindowDays,
                             @NotNull @Min(0) @Max(1440) Integer cancelDeadlineMinutes,
                             @NotNull @Min(1) @Max(20) Integer maxActiveReservations,
                             @NotNull @PositiveOrZero Long version) {}

    public record CreateReservation(@NotNull LocalDate date, @NotNull LocalTime startTime, @NotNull LocalTime endTime,
                                    @NotNull @Min(1) @Max(200) Integer headcount,
                                    @NotBlank @Size(max = 100) String purpose) {}

    public record Cancel(@Size(max = 200) String reason) {}

    public record CreateBlock(@NotNull LocalDate date, LocalTime startTime, LocalTime endTime,
                              @NotBlank @Size(max = 100) String reason, boolean cancelConflicts) {}

    /** A reservation as its owner (or a manager) sees it. */
    public record Reservation(Long id, Long roomId, String roomName, LocalDate date, String startTime, String endTime,
                              String startAt, String endAt, int headcount, String purpose, String status,
                              boolean cancelledByAdmin, String cancelReason, boolean cancellable, String createdAt) {}

    public record ReservationPage(List<Reservation> items, boolean hasNext) {}

    /**
     * A reservation on the shared timetable. Other members only see that the time is taken;
     * id, headcount and purpose are filled in for the owner and managers, reserverName for managers only.
     */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public record Slot(Long id, LocalDate date, String startTime, String endTime, String startAt, String endAt,
                       boolean mine, Integer headcount, String purpose, String reserverName) {}

    public record Block(Long id, LocalDate date, String startTime, String endTime, String startAt, String endAt,
                        String reason) {}

    public record Schedule(Long roomId, LocalDate from, LocalDate to, boolean canManage,
                           List<Slot> reservations, List<Block> blocks) {}

    public record BlockCreated(Block block, int cancelledReservations) {}
}
