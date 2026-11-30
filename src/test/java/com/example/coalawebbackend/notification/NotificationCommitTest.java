package com.example.coalawebbackend.notification;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.notification.service.NotificationWriter;
import com.example.coalawebbackend.domain.notification.entity.*;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.transaction.support.TransactionTemplate;

@SpringBootTest @Import(NotificationCommitTest.Config.class)
class NotificationCommitTest {
    @Autowired NotificationWriter writer;
    @Autowired UserRepository users;
    @Autowired PlatformTransactionManager transactions;
    @Autowired Signals signals;
    static class Signals {
        final List<Long> ids = new ArrayList<>();
        @TransactionalEventListener public void committed(NotificationWriter.Changed event) { ids.add(event.userId()); }
    }
    @TestConfiguration static class Config { @Bean Signals signals() { return new Signals(); } }
    @Test void publishesOnlyAfterCommitAndNeverOnRollback() {
        String key = UUID.randomUUID().toString();
        var user = users.saveAndFlush(User.builder().email(key + "@example.invalid").password("unused").name("Test")
                .githubId(key).studentId(key.substring(0,18)).department("CS").academicStatus(AcademicStatus.GENERAL)
                .role(UserRole.USER).verified(true).build());
        var tx = new TransactionTemplate(transactions);
        signals.ids.clear();
        tx.executeWithoutResult(status -> {
            writer.save(Notification.create(user, NotificationType.FEEDBACK, "title", "message", "/users/feedback/1"));
            assertThat(signals.ids).isEmpty();
            status.setRollbackOnly();
        });
        assertThat(signals.ids).isEmpty();
        tx.executeWithoutResult(status -> {
            writer.save(Notification.create(user, NotificationType.FEEDBACK, "title", "message", "/users/feedback/1"));
            assertThat(signals.ids).isEmpty();
        });
        assertThat(signals.ids).containsExactly(user.getId());
    }
}
