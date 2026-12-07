package com.example.coalawebbackend.clubroom;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.clubroom.*;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.domain.notification.entity.NotificationType;
import com.example.coalawebbackend.domain.notification.repository.NotificationRepository;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.time.*;
import java.util.Map;
import java.util.UUID;
import org.assertj.core.api.ThrowableAssert;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class ClubRoomIntegrationTest {
    static final ZoneId SEOUL = ZoneId.of("Asia/Seoul");
    // Monday 2026-12-07 08:00 KST
    static final Instant START = LocalDateTime.of(2026, 12, 7, 8, 0).atZone(SEOUL).toInstant();
    static final LocalDate TODAY = LocalDate.of(2026, 12, 7);
    static final LocalDate TOMORROW = TODAY.plusDays(1);

    static class MutableClock extends Clock {
        Instant now = START;
        @Override public ZoneId getZone() { return SEOUL; }
        @Override public Clock withZone(ZoneId zone) { return this; }
        @Override public Instant instant() { return now; }
    }

    @TestConfiguration
    static class ClockConfig {
        @Bean @Primary MutableClock testClock() { return new MutableClock(); }
    }

    @Autowired MutableClock clock;
    @Autowired ClubRoomService service;
    @Autowired ClubRoomRepository rooms;
    @Autowired UserRepository users;
    @Autowired NotificationRepository notifications;
    @Autowired JwtTokenProvider tokens;
    @Autowired MockMvc mvc;
    @MockitoBean LogoutTokenStore blacklist;
    User owner, other, staff;
    Long roomId;

    @BeforeEach void setup() {
        clock.now = START;
        owner = user(UserRole.USER, true); other = user(UserRole.USER, true); staff = user(UserRole.STAFF, true);
        roomId = rooms.saveAndFlush(new ClubRoom("코알라 동아리실", "공대 7호관 101호", 8, LocalTime.of(9, 0), LocalTime.of(22, 0))).getId();
    }

    User user(UserRole role, boolean verified) {
        String key = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(key + "@jbnu.ac.kr").password("unused").name("회원-" + key.substring(0, 4))
                .githubId(key).studentId(key.substring(0, 18)).department("CS").academicStatus(AcademicStatus.ENROLLED)
                .role(role).verified(verified).build());
    }

    String bearer(User user) {
        return "Bearer " + tokens.createToken(user.getId().toString(), Map.of("role", user.getRole().authority()), 60000);
    }

    ClubRoomDtos.Reservation reserve(User user, LocalDate date, int startHour, int startMinute, int endHour, int endMinute) {
        return service.reserve(user.getId(), roomId, new ClubRoomDtos.CreateReservation(date,
                LocalTime.of(startHour, startMinute), LocalTime.of(endHour, endMinute), 3, "알고리즘 스터디"));
    }

    static void expect(ErrorCode code, ThrowableAssert.ThrowingCallable call) {
        assertThatThrownBy(call).isInstanceOf(CustomException.class)
                .extracting(e -> ((CustomException) e).getErrorCode()).isEqualTo(code);
    }

    @Test void reservationIsConfirmedImmediatelyInSeoulTime() {
        var created = reserve(owner, TOMORROW, 13, 0, 14, 30);
        assertThat(created.id()).isNotNull();
        assertThat(created.status()).isEqualTo("CONFIRMED");
        assertThat(created.startTime()).isEqualTo("13:00");
        assertThat(created.endTime()).isEqualTo("14:30");
        assertThat(created.startAt()).isEqualTo("2026-12-08T13:00+09:00");
        assertThat(created.cancellable()).isTrue();
        assertThat(service.getRoom(owner.getId(), roomId).approval()).isEqualTo("IMMEDIATE");
    }

    @Test void overlappingReservationsAndBlockedTimesAreRejectedButAdjacentSlotsAreAllowed() {
        reserve(owner, TOMORROW, 13, 0, 14, 0);
        expect(ErrorCode.CLUB_ROOM_TIME_CONFLICT, () -> reserve(other, TOMORROW, 13, 30, 14, 30));
        expect(ErrorCode.CLUB_ROOM_TIME_CONFLICT, () -> reserve(other, TOMORROW, 12, 0, 15, 0));
        reserve(other, TOMORROW, 14, 0, 15, 0);
        reserve(other, TOMORROW, 12, 30, 13, 0);
    }

    @Test void slotAlignmentOperatingHoursAndOrderingAreValidated() {
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> reserve(owner, TOMORROW, 13, 15, 14, 0));
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> reserve(owner, TOMORROW, 14, 0, 14, 0));
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> reserve(owner, TOMORROW, 15, 0, 14, 0));
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> reserve(owner, TOMORROW, 8, 30, 10, 0));
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> reserve(owner, TOMORROW, 21, 0, 22, 30));
        reserve(owner, TOMORROW, 9, 0, 10, 0);
        reserve(owner, TOMORROW, 21, 0, 22, 0);
    }

    @Test void pastWindowDurationCapacityAndPerMemberLimitsAreEnforced() {
        clock.now = LocalDateTime.of(2026, 12, 7, 13, 10).atZone(SEOUL).toInstant();
        expect(ErrorCode.CLUB_ROOM_PAST_TIME, () -> reserve(owner, TODAY, 13, 0, 14, 0));
        expect(ErrorCode.CLUB_ROOM_PAST_TIME, () -> reserve(owner, TODAY.minusDays(1), 13, 0, 14, 0));
        reserve(owner, TODAY, 13, 30, 14, 0);
        reserve(owner, TODAY.plusDays(14), 10, 0, 11, 0);
        expect(ErrorCode.CLUB_ROOM_OUTSIDE_BOOKING_WINDOW, () -> reserve(owner, TODAY.plusDays(15), 10, 0, 11, 0));
        expect(ErrorCode.CLUB_ROOM_DURATION_EXCEEDED, () -> reserve(other, TOMORROW, 10, 0, 13, 30));
        expect(ErrorCode.CLUB_ROOM_CAPACITY_EXCEEDED, () -> service.reserve(other.getId(), roomId,
                new ClubRoomDtos.CreateReservation(TOMORROW, LocalTime.of(10, 0), LocalTime.of(11, 0), 9, "행사")));
        reserve(owner, TOMORROW, 10, 0, 11, 0);
        expect(ErrorCode.CLUB_ROOM_RESERVATION_LIMIT, () -> reserve(owner, TOMORROW, 11, 0, 12, 0));
        // Ended reservations no longer count against the limit.
        clock.now = LocalDateTime.of(2026, 12, 7, 14, 0).atZone(SEOUL).toInstant();
        reserve(owner, TOMORROW, 11, 0, 12, 0);
    }

    @Test void unverifiedMembersCannotReserve() {
        User unverified = user(UserRole.USER, false);
        expect(ErrorCode.EMAIL_NOT_VERIFIED, () -> reserve(unverified, TOMORROW, 10, 0, 11, 0));
    }

    @Test void sharedScheduleHidesOtherMembersDetails() throws Exception {
        reserve(owner, TOMORROW, 13, 0, 14, 0);
        String url = "/api/club-rooms/" + roomId + "/schedule?from=2026-12-07&to=2026-12-13";
        mvc.perform(get(url).header("Authorization", bearer(other)))
                .andExpect(status().isOk())
                .andExpect(header().string("Cache-Control", "private, no-store"))
                .andExpect(jsonPath("$.reservations[0].startTime").value("13:00"))
                .andExpect(jsonPath("$.reservations[0].mine").value(false))
                .andExpect(jsonPath("$.reservations[0].id").doesNotExist())
                .andExpect(jsonPath("$.reservations[0].purpose").doesNotExist())
                .andExpect(jsonPath("$.reservations[0].reserverName").doesNotExist());
        mvc.perform(get(url).header("Authorization", bearer(owner)))
                .andExpect(jsonPath("$.reservations[0].mine").value(true))
                .andExpect(jsonPath("$.reservations[0].purpose").value("알고리즘 스터디"))
                .andExpect(jsonPath("$.reservations[0].reserverName").doesNotExist());
        mvc.perform(get(url).header("Authorization", bearer(staff)))
                .andExpect(jsonPath("$.canManage").value(true))
                .andExpect(jsonPath("$.reservations[0].reserverName").value(owner.getName()));
        mvc.perform(get(url)).andExpect(status().isUnauthorized());
        mvc.perform(get("/api/club-rooms/" + roomId + "/schedule?from=2026-12-01&to=2027-01-31")
                .header("Authorization", bearer(owner))).andExpect(status().isBadRequest());
    }

    @Test void httpErrorsAreDistinguishable() throws Exception {
        reserve(owner, TOMORROW, 13, 0, 14, 0);
        String body = "{\"date\":\"2026-12-08\",\"startTime\":\"13:30\",\"endTime\":\"14:30\",\"headcount\":2,\"purpose\":\"회의\"}";
        mvc.perform(post("/api/club-rooms/" + roomId + "/reservations").header("Authorization", bearer(other))
                        .contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.errorCode").value("CLUB_ROOM_TIME_CONFLICT"));
        mvc.perform(post("/api/club-rooms/" + roomId + "/reservations").header("Authorization", bearer(other))
                        .contentType(MediaType.APPLICATION_JSON).content(body.replace("13:30", "15:00").replace("14:30", "16:00")))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.status").value("CONFIRMED"))
                .andExpect(jsonPath("$.id").isNumber());
    }

    @Test void ownerCancelsBeforeDeadlineOthersCannotAndManagersNotifyOnCancel() {
        var mine = reserve(owner, TOMORROW, 13, 0, 14, 0);
        expect(ErrorCode.CLUB_ROOM_RESERVATION_NOT_FOUND, () -> service.cancel(other.getId(), mine.id(), null));
        var cancelled = service.cancel(owner.getId(), mine.id(), null);
        assertThat(cancelled.status()).isEqualTo("CANCELLED");
        assertThat(cancelled.cancelledByAdmin()).isFalse();
        expect(ErrorCode.CLUB_ROOM_CANCEL_CLOSED, () -> service.cancel(owner.getId(), mine.id(), null));
        reserve(other, TOMORROW, 13, 0, 14, 0); // freed slot can be booked again

        var late = reserve(owner, TOMORROW, 15, 0, 16, 0);
        clock.now = LocalDateTime.of(2026, 12, 8, 15, 0).atZone(SEOUL).toInstant();
        expect(ErrorCode.CLUB_ROOM_CANCEL_CLOSED, () -> service.cancel(owner.getId(), late.id(), null));
        var byStaff = service.cancel(staff.getId(), late.id(), "시설 점검");
        assertThat(byStaff.cancelledByAdmin()).isTrue();
        assertThat(byStaff.cancelReason()).isEqualTo("시설 점검");
        var received = notifications.findTop30ByUserOrderByCreatedAtDesc(owner);
        assertThat(received).hasSize(1);
        assertThat(received.getFirst().getType()).isEqualTo(NotificationType.CLUB_ROOM);
        assertThat(received.getFirst().getMessage()).contains("2026-12-08 15:00~16:00", "시설 점검");
    }

    @Test void blocksRequireManagersAndOptionallyCancelConflictingReservations() {
        var booked = reserve(owner, TOMORROW, 13, 0, 14, 0);
        var request = new ClubRoomDtos.CreateBlock(TOMORROW, LocalTime.of(12, 0), LocalTime.of(18, 0), "정기 행사", false);
        expect(ErrorCode.ACCESS_DENIED, () -> service.block(owner.getId(), roomId, request));
        expect(ErrorCode.CLUB_ROOM_BLOCK_CONFLICT, () -> service.block(staff.getId(), roomId, request));

        var created = service.block(staff.getId(), roomId,
                new ClubRoomDtos.CreateBlock(TOMORROW, LocalTime.of(12, 0), LocalTime.of(18, 0), "정기 행사", true));
        assertThat(created.cancelledReservations()).isEqualTo(1);
        assertThat(service.mine(owner.getId(), ClubRoomDtos.Scope.UPCOMING, 0).items())
                .singleElement().satisfies(row -> {
                    assertThat(row.id()).isEqualTo(booked.id());
                    assertThat(row.status()).isEqualTo("CANCELLED");
                    assertThat(row.cancelledByAdmin()).isTrue();
                });
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(owner)).hasSize(1);
        expect(ErrorCode.CLUB_ROOM_TIME_CONFLICT, () -> reserve(other, TOMORROW, 17, 30, 18, 30));

        var schedule = service.schedule(other.getId(), roomId, TODAY, TODAY.plusDays(6));
        assertThat(schedule.reservations()).isEmpty();
        assertThat(schedule.blocks()).singleElement().satisfies(block -> {
            assertThat(block.reason()).isEqualTo("정기 행사");
            assertThat(block.startTime()).isEqualTo("12:00");
        });

        // Whole-day block defaults to operating hours.
        var wholeDay = service.block(staff.getId(), roomId,
                new ClubRoomDtos.CreateBlock(TODAY.plusDays(2), null, null, "휴무", false));
        assertThat(wholeDay.block().startTime()).isEqualTo("09:00");
        assertThat(wholeDay.block().endTime()).isEqualTo("22:00");

        expect(ErrorCode.ACCESS_DENIED, () -> service.unblock(owner.getId(), created.block().id()));
        service.unblock(staff.getId(), created.block().id());
        reserve(other, TOMORROW, 17, 30, 18, 30);
    }

    @Test void onlyManagersUpdateRoomPolicy() {
        var room = service.getRoom(owner.getId(), roomId);
        var update = new ClubRoomDtos.UpdateRoom("동아리실", "7호관 102호", 12, LocalTime.of(10, 0), LocalTime.of(21, 0),
                120, 7, 60, 2, room.version());
        expect(ErrorCode.ACCESS_DENIED, () -> service.updateRoom(owner.getId(), roomId, update));
        var updated = service.updateRoom(staff.getId(), roomId, update);
        assertThat(updated.openTime()).isEqualTo("10:00");
        assertThat(updated.cancelDeadlineMinutes()).isEqualTo(60);
        expect(ErrorCode.POST_NOT_EDITABLE, () -> service.updateRoom(staff.getId(), roomId, update));
        expect(ErrorCode.CLUB_ROOM_INVALID_TIME, () -> service.updateRoom(staff.getId(), roomId,
                new ClubRoomDtos.UpdateRoom("동아리실", null, 12, LocalTime.of(10, 15), LocalTime.of(21, 0),
                        120, 7, 60, 2, updated.version())));

        // New cancel deadline applies: 60 minutes before start.
        var booked = reserve(owner, TOMORROW, 13, 0, 14, 0);
        clock.now = LocalDateTime.of(2026, 12, 8, 12, 0).atZone(SEOUL).toInstant();
        expect(ErrorCode.CLUB_ROOM_CANCEL_CLOSED, () -> service.cancel(owner.getId(), booked.id(), null));
    }
}
