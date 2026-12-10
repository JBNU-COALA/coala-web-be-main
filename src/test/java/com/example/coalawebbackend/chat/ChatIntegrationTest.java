package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.chat.*;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.stream.IntStream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class ChatIntegrationTest {
    @Autowired ChatService service;
    @Autowired UserRepository users;
    @Autowired MockMvc mvc;
    @Autowired JwtTokenProvider tokens;
    @MockitoBean LogoutTokenStore logoutTokens;
    @MockitoBean ChatEventBridge events;
    @MockitoBean ChatPresence presence;
    User a;
    User b;
    User outsider;

    @BeforeEach void setup() {
        a = user(true);
        b = user(true);
        outsider = user(true);
    }

    User user(boolean verified) {
        String key = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(key + "@example.invalid").password("test-only")
                .name("Chat user").githubId(key).studentId(key.substring(0, 18)).department("CS")
                .academicStatus(AcademicStatus.ENROLLED).verified(verified).role(UserRole.USER).build());
    }

    ChatDtos.Room group() {
        return service.group(a.getId(), new ChatDtos.GroupRequest("Study chat", List.of(b.getId())));
    }

    ChatDtos.SendRequest text(String content) { return new ChatDtos.SendRequest(UUID.randomUUID(), content); }

    String bearer(User user) {
        return "Bearer " + tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_USER"), 60000);
    }

    @Autowired jakarta.persistence.EntityManager em;

    @Test void roomListKeepsPerMemberUnreadAndLastMessageWithBoundedQueries() {
        var room = group();
        service.send(a.getId(), room.id(), text("Before invitation 1"));
        service.send(a.getId(), room.id(), text("Before invitation 2"));
        var quiet = service.group(a.getId(), new ChatDtos.GroupRequest("Quiet", List.of(b.getId(), outsider.getId())));
        service.invite(a.getId(), room.id(), List.of(outsider.getId()));
        assertThat(service.list(outsider.getId(), 0, 30).items()).filteredOn(row -> row.id().equals(room.id())).singleElement()
                .satisfies(row -> { assertThat(row.lastMessage()).isNull(); assertThat(row.unreadCount()).isZero(); });
        var latest = service.send(b.getId(), room.id(), text("After invitation"));
        for (int index = 0; index < 8; index++) {
            service.send(a.getId(), service.group(a.getId(), new ChatDtos.GroupRequest("Room " + index, List.of(b.getId()))).id(), text("Hello " + index));
        }
        em.flush(); em.clear();
        var statistics = em.getEntityManagerFactory().unwrap(org.hibernate.SessionFactory.class).getStatistics();
        statistics.setStatisticsEnabled(true);
        statistics.clear();
        var mine = service.list(b.getId(), 0, 30).items();
        long statements = statistics.getPrepareStatementCount();
        statistics.setStatisticsEnabled(false);
        // viewer, rooms, rosters, people, last messages, unread counts, and one batch of message images
        assertThat(statements).isLessThanOrEqualTo(7);
        assertThat(mine).hasSize(10);
        assertThat(mine).filteredOn(row -> row.id().equals(room.id())).singleElement().satisfies(row -> {
            assertThat(row.lastMessage().id()).isEqualTo(latest.id());
            assertThat(row.unreadCount()).isEqualTo(2);
            assertThat(row.members()).hasSize(3);
        });
        assertThat(mine).filteredOn(row -> row.id().equals(quiet.id())).singleElement()
                .satisfies(row -> { assertThat(row.lastMessage()).isNull(); assertThat(row.unreadCount()).isZero(); });
        assertThat(mine).filteredOn(row -> row.name().startsWith("Room ")).hasSize(8)
                .allSatisfy(row -> { assertThat(row.unreadCount()).isEqualTo(1); assertThat(row.lastMessage().content()).startsWith("Hello "); });
        assertThat(service.list(outsider.getId(), 0, 30).items()).filteredOn(row -> row.id().equals(room.id())).singleElement()
                .satisfies(row -> { assertThat(row.lastMessage().id()).isEqualTo(latest.id()); assertThat(row.unreadCount()).isEqualTo(1); });
        assertThat(service.list(a.getId(), 0, 30).items()).filteredOn(row -> row.id().equals(room.id())).singleElement()
                .satisfies(row -> assertThat(row.unreadCount()).isEqualTo(1));
    }

    @Test void directRoomsAreSymmetricAndOnlyVerifiedDistinctUsersCanJoin() {
        var room = service.direct(a.getId(), b.getId());
        assertThat(service.direct(b.getId(), a.getId()).id()).isEqualTo(room.id());
        assertThat(room.members()).extracting(ChatDtos.Member::userId).containsExactlyInAnyOrder(a.getId(), b.getId());
        assertThat(service.list(outsider.getId(), 0, 30).items()).isEmpty();
        assertThatThrownBy(() -> service.direct(a.getId(), a.getId())).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> service.direct(a.getId(), user(false).getId())).isInstanceOf(CustomException.class);
    }

    @Test void retriesAreIdempotentAndConflictingPayloadsAreRejected() {
        var room = group();
        var request = text("안녕하세요 👋");
        var first = service.send(a.getId(), room.id(), request);
        assertThat(service.send(a.getId(), room.id(), request).id()).isEqualTo(first.id());
        assertThatThrownBy(() -> service.send(a.getId(), room.id(), new ChatDtos.SendRequest(request.clientMessageId(), "changed")))
                .isInstanceOfSatisfying(CustomException.class, e -> assertThat(e.getErrorCode()).isEqualTo(ErrorCode.CHAT_CONFLICT));
        assertThat(service.history(b.getId(), room.id(), null, 0L, 50).items()).hasSize(1);
    }

    @Test void historyCursorsReadReceiptsAndUnreadCountsAreConsistent() {
        var room = group();
        for (int i = 1; i <= 5; i++) service.send(a.getId(), room.id(), text("Message " + i));
        assertThat(service.get(a.getId(), room.id()).unreadCount()).isZero();
        assertThat(service.get(b.getId(), room.id()).unreadCount()).isEqualTo(5);
        var latest = service.history(b.getId(), room.id(), null, null, 2);
        assertThat(latest.items()).extracting(ChatDtos.Message::sequence).containsExactly(4L, 5L);
        assertThat(latest.hasMore()).isTrue();
        assertThat(service.history(b.getId(), room.id(), 4L, null, 2).items())
                .extracting(ChatDtos.Message::sequence).containsExactly(2L, 3L);
        assertThat(service.history(b.getId(), room.id(), null, 2L, 2).items())
                .extracting(ChatDtos.Message::sequence).containsExactly(3L, 4L);
        service.read(b.getId(), room.id(), 4);
        service.read(b.getId(), room.id(), 2);
        assertThat(service.get(b.getId(), room.id()).lastReadSequence()).isEqualTo(4);
        assertThat(service.get(b.getId(), room.id()).unreadCount()).isEqualTo(1);
        assertThatThrownBy(() -> service.read(b.getId(), room.id(), 6)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> service.history(b.getId(), room.id(), 2L, 2L, 2)).isInstanceOf(CustomException.class);
    }

    @Test void invitationsDoNotExposeEarlierHistoryAndLeavingRevokesAccess() {
        var room = group();
        service.send(a.getId(), room.id(), text("Before invitation"));
        assertThatThrownBy(() -> service.invite(b.getId(), room.id(), List.of(outsider.getId())))
                .isInstanceOf(CustomException.class);
        service.invite(a.getId(), room.id(), List.of(outsider.getId()));
        assertThat(service.history(outsider.getId(), room.id(), null, 0L, 50).items()).isEmpty();
        assertThat(service.get(outsider.getId(), room.id()).lastMessage()).isNull();
        service.send(a.getId(), room.id(), text("After invitation"));
        assertThat(service.history(outsider.getId(), room.id(), null, null, 50).items())
                .extracting(ChatDtos.Message::sequence).containsExactly(2L);
        service.leave(outsider.getId(), room.id());
        assertThatThrownBy(() -> service.get(outsider.getId(), room.id())).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> service.send(outsider.getId(), room.id(), text("not allowed"))).isInstanceOf(CustomException.class);
        service.invite(a.getId(), room.id(), List.of(outsider.getId()));
        assertThat(service.history(outsider.getId(), room.id(), null, 0L, 50).items()).isEmpty();
        service.leave(a.getId(), room.id());
        assertThat(service.get(b.getId(), room.id()).ownerId()).isEqualTo(b.getId());
    }

    @Test void restEndpointsRequireAuthenticationAndRoomMembership() throws Exception {
        var room = group();
        String base = "/api/chat/rooms/" + room.id();
        mvc.perform(get(base + "/messages")).andExpect(status().isUnauthorized());
        mvc.perform(get(base + "/messages").header("Authorization", bearer(outsider))).andExpect(status().isForbidden());
        mvc.perform(get(base + "/presence").header("Authorization", bearer(outsider))).andExpect(status().isForbidden());
        mvc.perform(post(base + "/messages").header("Authorization", bearer(outsider)).contentType(MediaType.APPLICATION_JSON)
                .content("{\"clientMessageId\":\"" + UUID.randomUUID() + "\",\"content\":\"intrusion\"}"))
                .andExpect(status().isForbidden());
        mvc.perform(post(base + "/messages").header("Authorization", bearer(a)).contentType(MediaType.APPLICATION_JSON)
                .content("{\"clientMessageId\":\"" + UUID.randomUUID() + "\",\"content\":\"hello\"}"))
                .andExpect(status().isOk()).andExpect(jsonPath("sequence").value(1));
        mvc.perform(get(base + "/messages").header("Authorization", bearer(b)))
                .andExpect(status().isOk()).andExpect(jsonPath("items[0].content").value("hello"));
        mvc.perform(post(base + "/messages").header("Authorization", bearer(a)).contentType(MediaType.APPLICATION_JSON)
                .content("{\"content\":\" \"}")).andExpect(status().isBadRequest());
        mvc.perform(get(base + "/messages?limit=101").header("Authorization", bearer(a))).andExpect(status().isBadRequest());
    }

    @Test
    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    void concurrentDirectCreationAndMessageSendsKeepOneRoomAndOrderedMessages() throws Exception {
        var barrier = new CyclicBarrier(6);
        try (var executor = Executors.newFixedThreadPool(6)) {
            List<Callable<String>> creations = IntStream.range(0, 6).mapToObj(i -> (Callable<String>) () -> {
                barrier.await(10, TimeUnit.SECONDS);
                return i % 2 == 0 ? service.direct(a.getId(), b.getId()).id() : service.direct(b.getId(), a.getId()).id();
            }).toList();
            var created = executor.invokeAll(creations, 30, TimeUnit.SECONDS);
            String roomId = created.getFirst().get();
            for (var future : created) assertThat(future.get()).isEqualTo(roomId);
            var duplicate = text("Retried concurrently");
            List<Callable<Long>> sends = IntStream.range(0, 6).mapToObj(i -> (Callable<Long>) () -> {
                barrier.await(10, TimeUnit.SECONDS);
                return service.send(a.getId(), roomId, i < 3 ? duplicate : text("Unique " + i)).sequence();
            }).toList();
            for (var future : executor.invokeAll(sends, 30, TimeUnit.SECONDS)) assertThat(future.get()).isPositive();
            assertThat(service.history(b.getId(), roomId, null, 0L, 50).items())
                    .extracting(ChatDtos.Message::sequence).containsExactly(1L, 2L, 3L, 4L);
        }
    }
}
