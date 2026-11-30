package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.EducationRuntimeLease;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.EntityManager;
import jakarta.persistence.LockModeType;
import java.time.Instant;
import java.util.UUID;
import java.util.function.Function;
import java.util.function.Supplier;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

@Service
public class EducationRuntimeOperations {
    private final EntityManager em;
    private final TransactionTemplate transactions;

    public EducationRuntimeOperations(EntityManager em, PlatformTransactionManager manager) {
        this.em = em;
        this.transactions = new TransactionTemplate(manager);
        this.transactions.setPropagationBehavior(TransactionDefinition.PROPAGATION_REQUIRES_NEW);
    }

    public <T> T execute(Long userId, Function<Reservation, T> operation) {
        var reservation = new Reservation(userId, UUID.randomUUID().toString());
        transactions.executeWithoutResult(status -> {
            // OpenEntityManagerInView can reuse one persistence context across these short transactions.
            em.clear();
            if (em.find(User.class, userId, LockModeType.PESSIMISTIC_WRITE) == null) {
                throw new CustomException(ErrorCode.ACCESS_DENIED);
            }
            var lease = em.find(EducationRuntimeLease.class, userId);
            if (lease != null && lease.getExpiresAt().isAfter(Instant.now())) {
                throw new CustomException(ErrorCode.RATE_LIMITED);
            }
            // Two sequential runtime requests each have a 120-second timeout.
            var expiry = Instant.now().plusSeconds(600);
            if (lease == null) em.persist(new EducationRuntimeLease(userId, reservation.token, expiry));
            else lease.renew(reservation.token, expiry);
        });
        try {
            return operation.apply(reservation);
        } finally {
            transactions.executeWithoutResult(status -> {
                em.clear();
                em.find(User.class, userId, LockModeType.PESSIMISTIC_WRITE);
                em.createQuery("delete from EducationRuntimeLease where userId = :userId and token = :token")
                        .setParameter("userId", userId).setParameter("token", reservation.token).executeUpdate();
            });
        }
    }

    public final class Reservation {
        private final Long userId;
        private final String token;

        private Reservation(Long userId, String token) { this.userId = userId; this.token = token; }

        public <T> T transaction(Supplier<T> action) {
            return transactions.execute(status -> {
                // Re-read both lease ownership and business versions after external runtime calls.
                em.clear();
                em.find(User.class, userId, LockModeType.PESSIMISTIC_WRITE);
                var lease = em.find(EducationRuntimeLease.class, userId);
                if (lease == null || !lease.getToken().equals(token) || !lease.getExpiresAt().isAfter(Instant.now())) {
                    throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
                }
                return action.get();
            });
        }
    }
}
