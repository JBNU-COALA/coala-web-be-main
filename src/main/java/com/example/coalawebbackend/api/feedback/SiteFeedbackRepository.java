package com.example.coalawebbackend.api.feedback;

import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

public interface SiteFeedbackRepository extends JpaRepository<SiteFeedback, Long> {
    Slice<SiteFeedback> findByAuthorIdOrderByCreatedAtDescIdDesc(Long authorId, Pageable pageable);
    Slice<SiteFeedback> findAllByOrderByCreatedAtDescIdDesc(Pageable pageable);
    Slice<SiteFeedback> findByStatusOrderByCreatedAtDescIdDesc(SiteFeedback.Status status, Pageable pageable);
}
