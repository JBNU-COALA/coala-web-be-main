package com.example.coalawebbackend.clubroom;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.clubroom.*;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.*;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** Not transactional: each request commits on its own, exactly as concurrent HTTP requests would. */
@SpringBootTest
class ClubRoomConcurrencyTest {
    @Autowired ClubRoomService service;
    @Autowired ClubRoomRepository rooms;
    @Autowired ClubRoomReservationRepository reservations;
    @Autowired UserRepository users;
    @MockitoBean LogoutTokenStore blacklist;
    final List<User> created = new ArrayList<>();
    Long roomId;

    @AfterEach void cleanup() {
        reservations.deleteAll(reservations.findAll().stream().filter(r -> r.getRoom().getId().equals(roomId)).toList());
        if (roomId != null) rooms.deleteById(roomId);
        users.deleteAll(created);
    }

    @Test void concurrentRequestsForOverlappingTimeProduceExactlyOneReservation() throws Exception {
        roomId = rooms.saveAndFlush(new ClubRoom("동시성 테스트실", null, 10, LocalTime.of(9, 0), LocalTime.of(22, 0))).getId();
        int contenders = 8;
        for (int i = 0; i < contenders; i++) {
            String key = UUID.randomUUID().toString();
            created.add(users.saveAndFlush(User.builder().email(key + "@jbnu.ac.kr").password("unused").name("동시" + i)
                    .githubId(key).studentId(key.substring(0, 18)).department("CS").academicStatus(AcademicStatus.ENROLLED)
                    .role(UserRole.USER).verified(true).build()));
        }
        LocalDate tomorrow = LocalDate.now(ZoneId.of("Asia/Seoul")).plusDays(1);
        ExecutorService pool = Executors.newFixedThreadPool(contenders);
        CountDownLatch start = new CountDownLatch(1);
        List<Future<Object>> results = new ArrayList<>();
        for (int i = 0; i < contenders; i++) {
            User user = created.get(i);
            // Different but overlapping ranges, all touching 14:00-14:30.
            LocalTime begin = i % 2 == 0 ? LocalTime.of(13, 30) : LocalTime.of(14, 0);
            results.add(pool.submit(() -> {
                start.await();
                try {
                    return service.reserve(user.getId(), roomId, new ClubRoomDtos.CreateReservation(
                            tomorrow, begin, begin.plusHours(1), 2, "동시 요청"));
                } catch (CustomException e) {
                    return e.getErrorCode();
                }
            }));
        }
        start.countDown();
        int success = 0, conflict = 0;
        for (Future<Object> result : results) {
            Object outcome = result.get(30, TimeUnit.SECONDS);
            if (outcome instanceof ClubRoomDtos.Reservation) success++;
            else if (outcome == ErrorCode.CLUB_ROOM_TIME_CONFLICT) conflict++;
            else fail("unexpected outcome " + outcome);
        }
        pool.shutdown();
        assertThat(success).isEqualTo(1);
        assertThat(conflict).isEqualTo(contenders - 1);
    }
}
