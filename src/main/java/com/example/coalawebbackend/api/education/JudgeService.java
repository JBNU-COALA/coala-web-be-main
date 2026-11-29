package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationCatalogService.*;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.entity.*;
import com.example.coalawebbackend.domain.moderation.service.*;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;

@Service @RequiredArgsConstructor
public class JudgeService {
    private final JudgeProblemRepository problems;
    private final JudgeSubmissionRepository submissions;
    private final PermissionService permissions;
    private final SanctionPolicyService sanctions;
    private final AdminAuditService audit;
    private final EntityManager em;
    private final PlatformTransactionManager transactions;
    private final EducationJson json;
    private final JudgeRuntime runtime;
    private static final Set<String> VERDICTS = Set.of("ACCEPTED", "WRONG_ANSWER", "COMPILE_ERROR",
            "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED", "OUTPUT_LIMIT_EXCEEDED", "RUNTIME_ERROR");

    @Transactional(readOnly = true)
    public Object problems() {
        return map("problems", problems.findByPublishedTrueOrderByIdAsc().stream().map(p ->
                map("id", p.getId(), "title", p.getTitle())).toList(), "available", runtime.configured());
    }
    @Transactional(readOnly = true)
    public Object problem(String id) { return view(published(id), false); }
    private JudgeProblem published(String id) {
        return problems.findById(id).filter(JudgeProblem::isPublished)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    Map<String, Object> view(JudgeProblem p, boolean admin) {
        var result = map("id", p.getId(), "title", p.getTitle(), "statement", p.getStatement(),
                "samples", json.object(p.getSamplesJson()).get("samples"), "languages", List.of("python", "cpp17"),
                "timeLimitMs", 2000, "memoryLimitMb", 128);
        if (admin) { result.put("tests", json.object(p.getTestsJson()).get("tests")); result.put("published", p.isPublished()); result.put("version", p.getVersion()); }
        return result;
    }
    private void staff(User actor) {
        permissions.assertModerator(actor);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
    }
    @Transactional(readOnly = true)
    public Object adminProblems(User actor) { staff(actor); return problems.findAll().stream().map(p -> view(p, true)).toList(); }
    @Transactional
    public Object save(String id, JudgeDtos.ProblemInput input, User actor) {
        staff(actor); require(id.matches("[a-z0-9][a-z0-9-]{0,79}"));
        for (var c : input.tests()) require(c.input().getBytes(StandardCharsets.UTF_8).length <= 32768 && c.output().getBytes(StandardCharsets.UTF_8).length <= 32768);
        var p = problems.findById(id).orElseGet(() -> new JudgeProblem(id));
        if (p.getVersion() != null && !p.getVersion().equals(input.version())) throw new CustomException(ErrorCode.EDUCATION_CONFLICT);
        p.update(input.title(), input.statement(), json.write(Map.of("samples", input.samples())), json.write(Map.of("tests", input.tests())), input.published());
        p = problems.saveAndFlush(p);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPDATE_EDUCATION, "judge-problem:" + id);
        return view(p, true);
    }
    private record Pending(String id, Object tests) {}
    // Commit ownership/rate-limit checks before waiting for the isolated executor.
    // Holding the user row lock during compilation would block unrelated services.
    public Object submit(JudgeDtos.Submission input, User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        require(input.source().getBytes(StandardCharsets.UTF_8).length <= 65536);
        if (!runtime.configured()) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        var tx = new TransactionTemplate(transactions);
        Pending pending = tx.execute(status -> {
            User current = em.find(User.class, actor.getId(), LockModeType.PESSIMISTIC_WRITE);
            if (current == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
            if (!current.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
            sanctions.assertCanWritePost(current);
            var now = LocalDateTime.now(ZoneOffset.UTC);
            submissions.expireAbandoned(now.minusMinutes(3), now);
            if (submissions.countByUser_IdAndCreatedAtAfter(current.getId(), now.minusMinutes(1)) >= 4
                    || submissions.existsByUser_IdAndVerdict(current.getId(), "RUNNING")) throw new CustomException(ErrorCode.RATE_LIMITED);
            var p = published(input.problemId());
            var row = submissions.saveAndFlush(new JudgeSubmission(current, p, input.language(), input.source(), now));
            return new Pending(row.getId(), json.object(p.getTestsJson()).get("tests"));
        });
        if (pending == null) throw new IllegalStateException("Submission was not saved");
        String verdict = "SYSTEM_ERROR", diagnostic = "";
        try {
            var result = runtime.submit(actor.getId(), input.problemId(), Map.of("language", input.language(), "source", input.source(), "tests", pending.tests()));
            Object code = result.get("verdict");
            if (code instanceof String value && VERDICTS.contains(value)) {
                verdict = value;
                if ("COMPILE_ERROR".equals(value) && result.get("diagnostic") instanceof String text) diagnostic = text.substring(0, Math.min(4000, text.length()));
            }
        } catch (RuntimeException ignored) { /* Retain an honest infrastructure verdict. */ }
        final String outcome = verdict, detail = diagnostic;
        return tx.execute(status -> {
            var row = submissions.findById(pending.id()).orElseThrow(); row.finish(outcome, detail);
            return submissionView(row);
        });
    }
    @Transactional
    public Object history(User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        var now = LocalDateTime.now(ZoneOffset.UTC); submissions.expireAbandoned(now.minusMinutes(3), now);
        return submissions.findTop50ByUser_IdOrderByCreatedAtDesc(actor.getId()).stream().map(this::submissionView).toList();
    }
    private Map<String, Object> submissionView(JudgeSubmission row) {
        return map("id", row.getId(), "problemId", row.getProblem().getId(), "title", row.getProblem().getTitle(),
                "language", row.getLanguage(), "verdict", row.getVerdict(), "diagnostic", row.getDiagnostic(),
                "createdAt", row.getCreatedAt(), "finishedAt", row.getFinishedAt());
    }
}
