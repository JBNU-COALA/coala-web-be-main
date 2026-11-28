package com.example.coalawebbackend.domain.knowledge.repository;

import com.example.coalawebbackend.domain.knowledge.entity.AgentContentReview;
import jakarta.persistence.LockModeType;
import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;

public interface AgentContentReviewRepository extends JpaRepository<AgentContentReview, String> {
    List<AgentContentReview> findByStatusOrderByCreatedAtAsc(String status, Pageable pageable);
    long countByStatusAndRecommendationAndUpdatedAtAfter(String status, String recommendation, java.time.LocalDateTime since);
    List<AgentContentReview> findTop500ByOrderByUpdatedAtDesc();

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select r from AgentContentReview r where r.id = :id")
    Optional<AgentContentReview> findForUpdate(String id);
}
