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
    @Column(nullable = false, length = 10) private String executionMode = "SUBMIT";
    @Column(nullable = false, columnDefinition = "text") private String stdinBase64 = "";
    @Column(nullable = false, columnDefinition = "text") private String stdoutBase64 = "";
    public String getStdin() { return decode(stdinBase64); }
    public String getStdout() { return decode(stdoutBase64); }
    private static String encode(String text) { return java.util.Base64.getEncoder().encodeToString(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)); }
    private static String decode(String text) { return new String(java.util.Base64.getDecoder().decode(text), java.nio.charset.StandardCharsets.UTF_8); }
    public boolean customRun() { return "RUN".equals(executionMode); }
    public void prepareRun(String input) { this.executionMode = "RUN"; this.stdinBase64 = encode(input); this.totalCases = 1; }
    public void finishRun(String verdict, String diagnostic, String output) {
        if (!customRun() || !active()) return;
        this.stdoutBase64 = encode(output);
        if ("OK".equals(verdict)) this.completedCases = 1;
        finish(verdict, diagnostic);
    }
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
