package com.example.coalawebbackend.domain.education;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
public interface JudgeSubmissionRepository extends JpaRepository<JudgeSubmission,String> {
    long countByUser_IdAndCreatedAtAfter(Long userId, LocalDateTime after);
    boolean existsByUser_IdAndVerdict(Long userId, String verdict);
    @Modifying @Query("update JudgeSubmission s set s.verdict = 'SYSTEM_ERROR', s.finishedAt = :now where s.verdict = 'RUNNING' and s.createdAt < :cutoff")
    int expireAbandoned(@Param("cutoff") LocalDateTime cutoff, @Param("now") LocalDateTime now);
    @EntityGraph(attributePaths = "problem") List<JudgeSubmission> findTop50ByUser_IdOrderByCreatedAtDesc(Long userId);
}
