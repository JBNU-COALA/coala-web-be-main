package com.example.coalawebbackend.domain.education;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
public interface JudgeSubmissionRepository extends JpaRepository<JudgeSubmission,String> {
    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    java.util.Optional<JudgeSubmission> findFirstByVerdictOrderByCreatedAtAscIdAsc(String verdict);
    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @Query("select s from JudgeSubmission s where s.id = :id")
    java.util.Optional<JudgeSubmission> lockById(@Param("id") String id);
    boolean existsByVerdict(String verdict);
    boolean existsByUser_IdAndVerdictIn(Long userId, java.util.Collection<String> verdicts);
    long countByUser_IdAndCreatedAtAfter(Long userId, LocalDateTime after);
    boolean existsByUser_IdAndVerdict(Long userId, String verdict);
    @Modifying @Query("update JudgeSubmission s set s.verdict = 'SYSTEM_ERROR', s.stage = 'FINISHED', s.finishedAt = :now, s.version = s.version + 1 where s.verdict = 'RUNNING' and coalesce(s.startedAt, s.createdAt) < :cutoff")
    int expireAbandoned(@Param("cutoff") LocalDateTime cutoff, @Param("now") LocalDateTime now);
    @EntityGraph(attributePaths = "problem") List<JudgeSubmission> findTop50ByUser_IdAndExecutionModeOrderByCreatedAtDesc(Long userId, String executionMode);
    @Query("select distinct s.problem.id from JudgeSubmission s where s.user.id = :userId and s.verdict = 'ACCEPTED'")
    List<String> acceptedProblemIds(@Param("userId") Long userId);
}
