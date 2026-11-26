package com.example.coalawebbackend.domain.education;

import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationSubmissionRepository extends JpaRepository<EducationSubmission, Long> {
    long countByUser_IdAndCreatedAtAfter(Long userId, LocalDateTime time);
    List<EducationSubmission> findTop100ByUser_IdOrderByIdDesc(Long userId);
}
