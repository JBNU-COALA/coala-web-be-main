package com.example.coalawebbackend.notification;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.notification.service.*;
import com.example.coalawebbackend.domain.info.entity.*;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.notification.repository.NotificationRepository;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.time.LocalDate;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class InterestNotificationIntegrationTest {
    @Autowired InterestNotificationService service;
    @Autowired UserRepository users;
    @Autowired InfoArticleRepository articles;
    @Autowired NotificationRepository notifications;
    User user() {
        var tag = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(tag + "@example.invalid").password("disabled")
                .name("Interest test").nickname(tag).githubId(tag).studentId(tag.substring(0, 18)).department("CS")
                .academicStatus(AcademicStatus.GENERAL).verified(true).role(UserRole.USER).build());
    }
    void article(String title, InfoCategory category, User author) {
        articles.saveAndFlush(InfoArticle.builder().title(title).category(category).tag("교육").meta("정보")
                .sourceName("Test").sourceDate(LocalDate.now()).content("새로운 교육 정보입니다.").imageUrl("").author(author).build());
    }
    @Test void matchesSynonymsWithoutSubstringFalsePositives() {
        assertThat(InterestMatcher.matches(List.of("인공지능"), "AI 연구 워크숍")).containsExactly("인공지능");
        assertThat(InterestMatcher.matches(List.of("AI"), "chair email training")).isEmpty();
        assertThat(InterestMatcher.matches(List.of("보안"), "Security internship")).containsExactly("보안");
    }
    @Test void deliveriesAreOptInRelevantPrivateAndIdempotentAcrossWorkers() throws Exception {
        User recipient = user(), unrelated = user(), author = user();
        article("AI 이전 정보", InfoCategory.RESOURCE, author);
        assertThat(service.get(recipient.getId()).enabled()).isFalse();
        service.save(recipient.getId(), new InterestNotificationService.Settings(true, List.of("인공지능"), List.of("resource"), false));
        service.save(unrelated.getId(), new InterestNotificationService.Settings(true, List.of("보안"), List.of(), false));
        article("AI 새 교육", InfoCategory.RESOURCE, author);
        article("AI 대회", InfoCategory.CONTEST, author);
        article("AI 내 글", InfoCategory.RESOURCE, recipient);
        article("일반 교육", InfoCategory.RESOURCE, author);
        try (var executor = Executors.newFixedThreadPool(2)) {
            var results = executor.invokeAll(List.<Callable<Integer>>of(() -> service.deliver(recipient.getId()), () -> service.deliver(recipient.getId())));
            assertThat(results.get(0).get() + results.get(1).get()).isEqualTo(1);
        }
        assertThat(service.deliver(unrelated.getId())).isZero();
        var received = notifications.findTop30ByUserOrderByCreatedAtDesc(recipient);
        assertThat(received).hasSize(1);
        assertThat(received.getFirst().getMessage()).contains("인공지능", "AI 새 교육");
        assertThat(notifications.findTop30ByUserOrderByCreatedAtDesc(unrelated)).isEmpty();
        service.save(recipient.getId(), new InterestNotificationService.Settings(false, List.of("인공지능"), List.of(), false));
        article("AI 추가 정보", InfoCategory.RESOURCE, author);
        assertThat(service.deliver(recipient.getId())).isZero();
    }
}
