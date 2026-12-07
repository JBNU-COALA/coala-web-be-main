package com.example.coalawebbackend.api.clubroom;

import com.example.coalawebbackend.api.notification.service.NotificationWriter;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService;
import com.example.coalawebbackend.domain.notification.entity.Notification;
import com.example.coalawebbackend.domain.notification.entity.NotificationType;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Club room reservations. Reservations are confirmed immediately; managers (STAFF and above) can cancel any
 * reservation and block periods. Every write that can overlap takes a row lock on the room first, so two
 * concurrent requests for the same time are serialised and only the first one succeeds.
 */
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class ClubRoomService {
    public static final ZoneId ZONE = ZoneId.of("Asia/Seoul");
    static final int MAX_SCHEDULE_DAYS = 31;
    private static final int PAGE_SIZE = 30;
    private static final DateTimeFormatter HH_MM = DateTimeFormatter.ofPattern("HH:mm");

    private final ClubRoomRepository rooms;
    private final ClubRoomReservationRepository reservations;
    private final ClubRoomBlockRepository blocks;
    private final UserRepository users;
    private final SanctionPolicyService sanctions;
    private final NotificationWriter notifications;
    private final Clock clock;

    private record Period(Instant start, Instant end) {
        long minutes() { return Duration.between(start, end).toMinutes(); }
    }

    public List<ClubRoomDtos.Room> listRooms(Long userId) {
        member(userId);
        return rooms.findByActiveTrueOrderByIdAsc().stream().map(this::toRoom).toList();
    }

    public ClubRoomDtos.Room getRoom(Long userId, Long roomId) {
        member(userId);
        return toRoom(activeRoom(roomId));
    }

    @Transactional
    public ClubRoomDtos.Room updateRoom(Long userId, Long roomId, ClubRoomDtos.UpdateRoom request) {
        manager(member(userId));
        ClubRoom room = rooms.findForUpdate(roomId).orElseThrow(() -> new CustomException(ErrorCode.CLUB_ROOM_NOT_FOUND));
        if (request.version() != room.getVersion()) throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
        if (!aligned(request.openTime()) || !aligned(request.closeTime()) || !request.closeTime().isAfter(request.openTime())
                || request.maxDurationMinutes() % ClubRoom.SLOT_MINUTES != 0) {
            throw new CustomException(ErrorCode.CLUB_ROOM_INVALID_TIME);
        }
        room.update(request, clock.instant());
        rooms.flush();
        return toRoom(room);
    }

    public ClubRoomDtos.Schedule schedule(Long userId, Long roomId, LocalDate from, LocalDate to) {
        User actor = member(userId);
        if (from == null || to == null || to.isBefore(from) || ChronoUnit.DAYS.between(from, to) >= MAX_SCHEDULE_DAYS) {
            throw new CustomException(ErrorCode.VALIDATION_FAILED);
        }
        ClubRoom room = activeRoom(roomId);
        Instant start = from.atStartOfDay(ZONE).toInstant();
        Instant end = to.plusDays(1).atStartOfDay(ZONE).toInstant();
        boolean manager = actor.getRole().canModerate();
        var slots = reservations.findOverlapping(room.getId(), ClubRoomReservation.Status.CONFIRMED, start, end).stream()
                .map(row -> toSlot(row, actor, manager)).toList();
        var blocked = blocks.findOverlapping(room.getId(), start, end).stream().map(this::toBlock).toList();
        return new ClubRoomDtos.Schedule(room.getId(), from, to, manager, slots, blocked);
    }

    @Transactional
    public ClubRoomDtos.Reservation reserve(Long userId, Long roomId, ClubRoomDtos.CreateReservation request) {
        User actor = member(userId);
        sanctions.assertCanWritePost(actor);
        ClubRoom room = rooms.findForUpdate(roomId).filter(ClubRoom::isActive)
                .orElseThrow(() -> new CustomException(ErrorCode.CLUB_ROOM_NOT_FOUND));
        Period period = period(room, request.date(), request.startTime(), request.endTime());
        Instant now = clock.instant();
        if (!period.start().isAfter(now)) throw new CustomException(ErrorCode.CLUB_ROOM_PAST_TIME);
        if (request.date().isAfter(now.atZone(ZONE).toLocalDate().plusDays(room.getBookingWindowDays()))) {
            throw new CustomException(ErrorCode.CLUB_ROOM_OUTSIDE_BOOKING_WINDOW);
        }
        if (period.minutes() > room.getMaxDurationMinutes()) throw new CustomException(ErrorCode.CLUB_ROOM_DURATION_EXCEEDED);
        if (request.headcount() > room.getCapacity()) throw new CustomException(ErrorCode.CLUB_ROOM_CAPACITY_EXCEEDED);
        // The room row lock is held from here to commit: checks and insert are atomic per room.
        if (!reservations.findOverlapping(room.getId(), ClubRoomReservation.Status.CONFIRMED, period.start(), period.end()).isEmpty()
                || !blocks.findOverlapping(room.getId(), period.start(), period.end()).isEmpty()) {
            throw new CustomException(ErrorCode.CLUB_ROOM_TIME_CONFLICT);
        }
        if (reservations.countUpcoming(room.getId(), actor.getId(), ClubRoomReservation.Status.CONFIRMED, now)
                >= room.getMaxActiveReservations()) {
            throw new CustomException(ErrorCode.CLUB_ROOM_RESERVATION_LIMIT);
        }
        var row = reservations.saveAndFlush(new ClubRoomReservation(room, actor, period.start(), period.end(),
                request.headcount(), request.purpose(), now));
        return toReservation(row, actor);
    }

    public ClubRoomDtos.ReservationPage mine(Long userId, ClubRoomDtos.Scope scope, int page) {
        User actor = member(userId);
        if (page < 0 || page > 10000) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        var pageable = PageRequest.of(page, PAGE_SIZE);
        Instant now = clock.instant();
        var rows = scope == ClubRoomDtos.Scope.PAST
                ? reservations.findPastByUser(actor.getId(), now, pageable)
                : reservations.findUpcomingByUser(actor.getId(), now, pageable);
        return new ClubRoomDtos.ReservationPage(rows.getContent().stream().map(row -> toReservation(row, actor)).toList(),
                rows.hasNext());
    }

    @Transactional
    public ClubRoomDtos.Reservation cancel(Long userId, Long reservationId, String reason) {
        User actor = member(userId);
        var row = reservations.findById(reservationId)
                .orElseThrow(() -> new CustomException(ErrorCode.CLUB_ROOM_RESERVATION_NOT_FOUND));
        boolean owner = row.getUser().getId().equals(actor.getId());
        boolean manager = actor.getRole().canModerate();
        // Do not reveal other members' reservation ids.
        if (!owner && !manager) throw new CustomException(ErrorCode.CLUB_ROOM_RESERVATION_NOT_FOUND);
        if (!cancellable(row, actor)) throw new CustomException(ErrorCode.CLUB_ROOM_CANCEL_CLOSED);
        boolean byAdmin = !owner;
        row.cancel(actor.getId(), byAdmin, byAdmin ? reason : null, clock.instant());
        reservations.flush(); // surfaces a concurrent cancel as an optimistic-lock conflict (409)
        if (byAdmin) notifyCancelled(row, reason);
        return toReservation(row, actor);
    }

    @Transactional
    public ClubRoomDtos.BlockCreated block(Long userId, Long roomId, ClubRoomDtos.CreateBlock request) {
        User actor = member(userId);
        manager(actor);
        ClubRoom room = rooms.findForUpdate(roomId).filter(ClubRoom::isActive)
                .orElseThrow(() -> new CustomException(ErrorCode.CLUB_ROOM_NOT_FOUND));
        LocalTime startTime = request.startTime() == null ? room.getOpenTime() : request.startTime();
        LocalTime endTime = request.endTime() == null ? room.getCloseTime() : request.endTime();
        Period period = period(room, request.date(), startTime, endTime);
        Instant now = clock.instant();
        if (!period.end().isAfter(now)) throw new CustomException(ErrorCode.CLUB_ROOM_PAST_TIME);
        if (!blocks.findOverlapping(room.getId(), period.start(), period.end()).isEmpty()) {
            throw new CustomException(ErrorCode.CLUB_ROOM_TIME_CONFLICT);
        }
        var conflicts = reservations.findOverlapping(room.getId(), ClubRoomReservation.Status.CONFIRMED, period.start(), period.end());
        if (!conflicts.isEmpty() && !request.cancelConflicts()) throw new CustomException(ErrorCode.CLUB_ROOM_BLOCK_CONFLICT);
        String reason = "관리자 이용 제한: " + request.reason().strip();
        for (var row : conflicts) {
            row.cancel(actor.getId(), true, reason, now);
            notifyCancelled(row, reason);
        }
        var saved = blocks.saveAndFlush(new ClubRoomBlock(room, period.start(), period.end(), request.reason(), actor.getId(), now));
        return new ClubRoomDtos.BlockCreated(toBlock(saved), conflicts.size());
    }

    @Transactional
    public void unblock(Long userId, Long blockId) {
        manager(member(userId));
        var row = blocks.findById(blockId).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        blocks.delete(row);
        blocks.flush();
    }

    // --- rules ---

    private User member(Long userId) {
        User user = users.findById(userId).orElseThrow(() -> new CustomException(ErrorCode.USER_NOT_FOUND));
        if (!user.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        return user;
    }

    private void manager(User user) {
        if (!user.getRole().canModerate()) throw new CustomException(ErrorCode.ACCESS_DENIED);
    }

    private ClubRoom activeRoom(Long roomId) {
        return rooms.findById(roomId).filter(ClubRoom::isActive)
                .orElseThrow(() -> new CustomException(ErrorCode.CLUB_ROOM_NOT_FOUND));
    }

    private static boolean aligned(LocalTime time) {
        return time.getSecond() == 0 && time.getNano() == 0 && time.getMinute() % ClubRoom.SLOT_MINUTES == 0;
    }

    /** Validates a same-day Asia/Seoul time range against slot size and operating hours. */
    private Period period(ClubRoom room, LocalDate date, LocalTime start, LocalTime end) {
        if (date == null || start == null || end == null || !aligned(start) || !aligned(end) || !end.isAfter(start)
                || start.isBefore(room.getOpenTime()) || end.isAfter(room.getCloseTime())) {
            throw new CustomException(ErrorCode.CLUB_ROOM_INVALID_TIME);
        }
        return new Period(date.atTime(start).atZone(ZONE).toInstant(), date.atTime(end).atZone(ZONE).toInstant());
    }

    private boolean cancellable(ClubRoomReservation row, User actor) {
        if (!row.isActive()) return false;
        Instant now = clock.instant();
        if (!row.getEndAt().isAfter(now)) return false;
        if (actor.getRole().canModerate()) return true;
        if (!row.getUser().getId().equals(actor.getId())) return false;
        return now.isBefore(row.getStartAt().minus(Duration.ofMinutes(row.getRoom().getCancelDeadlineMinutes())));
    }

    private void notifyCancelled(ClubRoomReservation row, String reason) {
        ZonedDateTime start = row.getStartAt().atZone(ZONE);
        String when = start.toLocalDate() + " " + HH_MM.format(start) + "~" + HH_MM.format(row.getEndAt().atZone(ZONE));
        String message = when + " " + row.getRoom().getName() + " 예약이 관리자에 의해 취소되었습니다."
                + (reason == null || reason.isBlank() ? "" : " 사유: " + reason.strip());
        notifications.save(Notification.create(row.getUser(), NotificationType.CLUB_ROOM, "동아리실 예약 취소",
                message.length() > 250 ? message.substring(0, 250) : message, "/club-room"));
    }

    // --- mapping ---

    private ClubRoomDtos.Room toRoom(ClubRoom room) {
        return new ClubRoomDtos.Room(room.getId(), room.getName(), room.getLocation(), room.getCapacity(),
                HH_MM.format(room.getOpenTime()), HH_MM.format(room.getCloseTime()), ClubRoom.SLOT_MINUTES,
                room.getMaxDurationMinutes(), room.getBookingWindowDays(), room.getCancelDeadlineMinutes(),
                room.getMaxActiveReservations(), ZONE.getId(), "IMMEDIATE", room.getVersion());
    }

    private ClubRoomDtos.Reservation toReservation(ClubRoomReservation row, User actor) {
        ZonedDateTime start = row.getStartAt().atZone(ZONE);
        ZonedDateTime end = row.getEndAt().atZone(ZONE);
        return new ClubRoomDtos.Reservation(row.getId(), row.getRoom().getId(), row.getRoom().getName(), start.toLocalDate(),
                HH_MM.format(start), HH_MM.format(end), start.toOffsetDateTime().toString(), end.toOffsetDateTime().toString(),
                row.getHeadcount(), row.getPurpose(), row.getStatus().name(), row.isCancelledByAdmin(), row.getCancelReason(),
                cancellable(row, actor), row.getCreatedAt().toString());
    }

    private ClubRoomDtos.Slot toSlot(ClubRoomReservation row, User actor, boolean manager) {
        ZonedDateTime start = row.getStartAt().atZone(ZONE);
        ZonedDateTime end = row.getEndAt().atZone(ZONE);
        boolean mine = row.getUser().getId().equals(actor.getId());
        boolean detailed = mine || manager;
        return new ClubRoomDtos.Slot(detailed ? row.getId() : null, start.toLocalDate(), HH_MM.format(start), HH_MM.format(end),
                start.toOffsetDateTime().toString(), end.toOffsetDateTime().toString(), mine,
                detailed ? row.getHeadcount() : null, detailed ? row.getPurpose() : null,
                manager ? row.getUser().getName() : null);
    }

    private ClubRoomDtos.Block toBlock(ClubRoomBlock row) {
        ZonedDateTime start = row.getStartAt().atZone(ZONE);
        ZonedDateTime end = row.getEndAt().atZone(ZONE);
        return new ClubRoomDtos.Block(row.getId(), start.toLocalDate(), HH_MM.format(start), HH_MM.format(end),
                start.toOffsetDateTime().toString(), end.toOffsetDateTime().toString(), row.getReason());
    }
}
