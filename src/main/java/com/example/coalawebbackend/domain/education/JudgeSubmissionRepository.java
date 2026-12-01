package com.example.coalawebbackend.domain.education;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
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
    interface Summary {
        String getId();
        String getProblemId();
        String getTitle();
        String getLanguage();
        String getVerdict();
        String getDiagnostic();
        String getStage();
        int getCompletedCases();
        int getTotalCases();
        long getVersion();
        LocalDateTime getCreatedAt();
        LocalDateTime getFinishedAt();
    }
    interface OwnedDetail extends Summary {
        String getSource();
        String getExecutionMode();
        String getStdoutBase64();
    }
    @Query("""
            select s.id as id, p.id as problemId, p.title as title, s.language as language,
                   s.verdict as verdict, s.diagnostic as diagnostic, s.stage as stage,
                   s.completedCases as completedCases, s.totalCases as totalCases,
                   s.version as version, s.createdAt as createdAt, s.finishedAt as finishedAt
            from JudgeSubmission s join s.problem p
            where s.user.id = :userId and s.executionMode = 'SUBMIT'
            order by s.createdAt desc, s.id desc
            """)
    List<Summary> history(@Param("userId") Long userId, Pageable pageable);
    @Query("""
            select s.id as id, p.id as problemId, p.title as title, s.language as language,
                   s.verdict as verdict, s.diagnostic as diagnostic, s.stage as stage,
                   s.completedCases as completedCases, s.totalCases as totalCases,
                   s.version as version, s.createdAt as createdAt, s.finishedAt as finishedAt,
                   s.source as source, s.executionMode as executionMode, s.stdoutBase64 as stdoutBase64
            from JudgeSubmission s join s.problem p where s.id = :id and s.user.id = :userId
            """)
    Optional<OwnedDetail> ownedDetail(@Param("id") String id, @Param("userId") Long userId);
    @Query("select distinct s.problem.id from JudgeSubmission s where s.user.id = :userId and s.verdict = 'ACCEPTED'")
    List<String> acceptedProblemIds(@Param("userId") Long userId);
}
