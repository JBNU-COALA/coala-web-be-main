package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.UUID;
import lombok.*;

@Entity @Table(name = "judge_submissions") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class JudgeSubmission {
    @Id @Column(length = 36) private String id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "user_id", nullable = false) private User user;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "problem_id", nullable = false) private JudgeProblem problem;
    @Column(nullable = false, length = 20) private String language;
    @Column(nullable = false, columnDefinition = "text") private String source;
    @Column(nullable = false, length = 40) private String verdict;
    @Column(nullable = false, columnDefinition = "text") private String diagnostic;
    @Column(nullable = false) private LocalDateTime createdAt;
    private LocalDateTime finishedAt;
    @Column(nullable = false) private int completedCases;
    @Column(nullable = false) private int totalCases;
    @Column(nullable = false, length = 20) private String stage = "QUEUED";
    @Column(nullable = false, columnDefinition = "text") private String testsJson = "{}";
    private LocalDateTime startedAt;
    @Version private long version;
    public void prepare(String testsJson, int totalCases) { this.testsJson = testsJson; this.totalCases = totalCases; }
    public void start() { this.verdict = "RUNNING"; this.stage = "COMPILING"; this.startedAt = LocalDateTime.now(java.time.ZoneOffset.UTC); }
    public boolean active() { return "RUNNING".equals(verdict) || "QUEUED".equals(verdict); }
    public void progress(int completed) {
        if (!"RUNNING".equals(verdict) || completed < completedCases || completed > totalCases) return;
        this.completedCases = completed; this.stage = "TESTING";
    }
    public JudgeSubmission(User user, JudgeProblem problem, String language, String source, LocalDateTime now) {
        this.id = UUID.randomUUID().toString(); this.user = user; this.problem = problem;
        this.language = language; this.source = source; this.verdict = "QUEUED"; this.diagnostic = ""; this.createdAt = now;
    }
    public void finish(String verdict, String diagnostic) { if (!active()) return; this.stage = "FINISHED"; if ("ACCEPTED".equals(verdict)) this.completedCases = totalCases; this.verdict = verdict; this.diagnostic = diagnostic; this.finishedAt = LocalDateTime.now(java.time.ZoneOffset.UTC); }
}
