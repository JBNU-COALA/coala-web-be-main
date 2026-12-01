package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationSupport.*;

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
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;

@Service @RequiredArgsConstructor
public class JudgeService {
    private final JudgeProblemRepository problems;
    private final JudgeTrackRepository tracks;
    private final JudgeConceptRepository concepts;
    private final JudgeSubmissionRepository submissions;
    private final PermissionService permissions;
    private final SanctionPolicyService sanctions;
    private final AdminAuditService audit;
    private final EntityManager em;
    private final PlatformTransactionManager transactions;
    private final EducationJson json;
    private final JudgeRuntime runtime;
    private final org.springframework.context.ApplicationEventPublisher events;
    private static final Set<String> VERDICTS = Set.of("ACCEPTED", "WRONG_ANSWER", "COMPILE_ERROR",
            "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED", "OUTPUT_LIMIT_EXCEEDED", "RUNTIME_ERROR");
    private static final String[] TIERS = {"BASIC", "INTERMEDIATE", "ADVANCED"};
    private static final int STAGES_PER_TIER = 5;

    private record ConceptView(String id, String title, JudgeConcept.Kind kind) {}
    private record Difficulty(String tier, int stage) {}

    private Difficulty difficulty(Integer level) {
        if (level == null) return null;
        int index = level - 1;
        return new Difficulty(TIERS[index / STAGES_PER_TIER], index % STAGES_PER_TIER + 1);
    }

    @Transactional(readOnly = true)
    public Object problems(User actor) {
        var summaries = problems.publishedSummaries();
        var accepted = actor == null ? Set.<String>of() : new HashSet<>(submissions.acceptedProblemIds(actor.getId()));
        var catalog = new LinkedHashMap<String, ConceptView>();
        var tagsByProblem = new HashMap<String, List<String>>();
        for (var assignment : problems.publishedConceptAssignments()) {
            catalog.putIfAbsent(assignment.getConceptId(),
                    new ConceptView(assignment.getConceptId(), assignment.getTitle(), assignment.getKind()));
            tagsByProblem.computeIfAbsent(assignment.getProblemId(), ignored -> new ArrayList<>()).add(assignment.getConceptId());
        }
        var usedTracks = new HashSet<String>();
        var rows = summaries.stream().map(p -> {
            usedTracks.add(p.getTrackId());
            return map("id", p.getId(), "title", p.getTitle(), "trackId", p.getTrackId(),
                    "level", p.getLevel(), "difficulty", difficulty(p.getLevel()), "goal", p.getGoal(),
                    "conceptIds", tagsByProblem.getOrDefault(p.getId(), List.of()), "solved", accepted.contains(p.getId()));
        }).toList();
        var topics = tracks.findAllByOrderBySortOrderAscIdAsc().stream()
                .filter(track -> usedTracks.contains(track.getId())).map(this::trackView).toList();
        return map("problems", rows, "tracks", topics, "concepts", catalog.values(), "available", runtime.configured());
    }
    @Transactional(readOnly = true)
    public Object problem(String id) {
        var p = problems.publishedDetail(id)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        var learning = learningView(p.getTrackId(), p.getTrackTitle(), p.getLevel(), p.getGoal(), p.getHint(), p.getExplanation());
        var tags = problems.publishedConceptAssignments(id).stream()
                .map(c -> new ConceptView(c.getConceptId(), c.getTitle(), c.getKind())).toList();
        return problemView(p.getId(), p.getTitle(), p.getStatement(), p.getSamplesJson(), learning, tags);
    }
    private JudgeProblem published(String id) {
        return problems.findById(id).filter(JudgeProblem::isPublished)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    Map<String, Object> view(JudgeProblem p, boolean admin) {
        var result = problemView(p.getId(), p.getTitle(), p.getStatement(), p.getSamplesJson(), learningView(p),
                p.getConcepts().stream().map(c -> new ConceptView(c.getId(), c.getTitle(), c.getKind()))
                        .sorted(Comparator.comparing(ConceptView::kind).thenComparing(ConceptView::title).thenComparing(ConceptView::id)).toList());
        if (admin) { result.put("tests", json.object(p.getTestsJson()).get("tests")); result.put("published", p.isPublished()); result.put("version", p.getVersion()); }
        return result;
    }
    private Map<String, Object> problemView(String id, String title, String statement, String samplesJson,
            Map<String, Object> learning, List<ConceptView> tags) {
        return map("id", id, "title", title, "statement", statement,
                "samples", json.object(samplesJson).get("samples"), "languages", List.of("python", "cpp17"),
                "timeLimitMs", 2000, "memoryLimitMb", 128, "learning", learning, "concepts", tags);
    }
    private Map<String, Object> trackView(JudgeTrack track) {
        return map("id", track.getId(), "title", track.getTitle(), "description", track.getDescription());
    }
    private Map<String, Object> learningView(JudgeProblem p) {
        if (p.getTrack() == null) return null;
        return learningView(p.getTrack().getId(), p.getTrack().getTitle(), p.getLearningLevel(), p.getLearningGoal(), p.getHint(), p.getExplanation());
    }
    private Map<String, Object> learningView(String trackId, String trackTitle, Integer level, String goal, String hint, String explanation) {
        if (trackId == null) return null;
        return map("trackId", trackId, "trackTitle", trackTitle, "level", level, "difficulty", difficulty(level),
                "goal", goal, "hint", hint, "explanation", explanation);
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
        if (input.learning() != null) {
            var learning = input.learning();
            require((learning.trackId() == null) == (learning.level() == null));
            require(learning.level() == null || (learning.level() >= 1 && learning.level() <= 15));
            var track = learning.trackId() == null ? null : tracks.findById(learning.trackId())
                    .orElseThrow(() -> new CustomException(ErrorCode.VALIDATION_FAILED));
            p.updateLearning(track, learning.level(), learning.goal(), learning.hint(), learning.explanation());
        }
        if (input.conceptIds() != null) {
            var ids = new LinkedHashSet<>(input.conceptIds());
            var assigned = concepts.findAllById(ids);
            require(ids.size() == input.conceptIds().size() && assigned.size() == ids.size());
            p.updateConcepts(new LinkedHashSet<>(assigned));
        }
        p = problems.saveAndFlush(p);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPDATE_EDUCATION, "judge-problem:" + id);
        return view(p, true);
    }
    // Persist the queue item before returning; any Pod can claim it after a restart.
    @Transactional
    public Object submit(JudgeDtos.Submission input, User actor) {
        return enqueue(input, actor, null);
    }
    @Transactional
    public Object run(JudgeDtos.Run input, User actor) {
        require(input.input().getBytes(StandardCharsets.UTF_8).length <= 32768);
        return enqueue(new JudgeDtos.Submission(input.problemId(), input.language(), input.source()), actor, input.input());
    }
    private Object enqueue(JudgeDtos.Submission input, User actor, String stdin) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        require(input.source().getBytes(StandardCharsets.UTF_8).length <= 65536 && input.source().indexOf('\0') < 0);
        if (!runtime.configured()) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        User current = em.find(User.class, actor.getId(), LockModeType.PESSIMISTIC_WRITE);
        if (current == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        if (!current.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        sanctions.assertCanWritePost(current);
        var now = LocalDateTime.now(ZoneOffset.UTC);
        submissions.expireAbandoned(now.minusMinutes(3), now);
        if (submissions.countByUser_IdAndCreatedAtAfter(current.getId(), now.minusMinutes(1)) >= 4
                || submissions.existsByUser_IdAndVerdictIn(current.getId(), List.of("QUEUED", "RUNNING")))
            throw new CustomException(ErrorCode.RATE_LIMITED);
        var problem = published(input.problemId());
        var row = new JudgeSubmission(current, problem, input.language(), input.source(), now);
        if (stdin != null) row.prepareRun(stdin);
        else {
            var tests = (List<?>) json.object(problem.getTestsJson()).get("tests");
            row.prepare(problem.getTestsJson(), tests.size());
        }
        submissions.saveAndFlush(row);
        signal(row);
        return submissionView(row);
    }
    private record Job(String id, Long userId, String problemId, String language, String source, Object tests, boolean customRun, String stdin) {}
    public void processNext() {
        var tx = new TransactionTemplate(transactions);
        Job job = tx.execute(status -> {
            if (em.find(JudgeQueueGate.class, 1L, LockModeType.PESSIMISTIC_WRITE) == null)
                throw new IllegalStateException("Judge queue migration is required");
            var now = LocalDateTime.now(ZoneOffset.UTC);
            submissions.expireAbandoned(now.minusMinutes(3), now);
            if (submissions.existsByVerdict("RUNNING")) return null;
            var row = submissions.findFirstByVerdictOrderByCreatedAtAscIdAsc("QUEUED").orElse(null);
            if (row == null) return null;
            em.refresh(row);
            if (!"QUEUED".equals(row.getVerdict())) return null;
            row.start(); signal(row);
            return new Job(row.getId(), row.getUser().getId(), row.getProblem().getId(), row.getLanguage(),
                    row.getSource(), row.customRun() ? null : json.object(row.getTestsJson()).get("tests"), row.customRun(), row.getStdin());
        });
        if (job == null) return;
        String verdict = "SYSTEM_ERROR", diagnostic = "", stdout = "";
        try {
            var result = job.customRun()
                ? runtime.run(job.userId(), job.problemId(), Map.of("language", job.language(), "source", job.source(), "input", job.stdin()))
                : runtime.submitProgress(job.userId(), job.problemId(), Map.of("language", job.language(),
                    "source", job.source(), "tests", job.tests(), "submissionId", job.id()), completed ->
                tx.executeWithoutResult(status -> {
                    var row = submissions.lockById(job.id()).orElseThrow();
                    if (!"RUNNING".equals(row.getVerdict())) return;
                    if (completed < row.getCompletedCases() || completed > row.getTotalCases())
                        throw new IllegalStateException("Invalid case progress");
                    if (completed == row.getCompletedCases() && "TESTING".equals(row.getStage())) return;
                    row.progress(completed); signal(row);
                }));
            Object code = result.get("verdict");
            boolean allowed = code instanceof String && (job.customRun()
                ? Set.of("OK", "COMPILE_ERROR", "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED", "OUTPUT_LIMIT_EXCEEDED", "RUNTIME_ERROR").contains(code)
                : VERDICTS.contains(code));
            if (allowed && code instanceof String value) {
                if (job.customRun()) {
                    if (!(result.get("stdout") instanceof String output) || output.length() > 65536)
                        throw new IllegalStateException("Invalid run output");
                    stdout = output;
                }
                verdict = value;
                if ("COMPILE_ERROR".equals(value) && result.get("diagnostic") instanceof String text)
                    diagnostic = text.substring(0, Math.min(4000, text.length()));
            }
        } catch (RuntimeException ignored) { /* Infrastructure failure is never a wrong answer. */ }
        String outcome = verdict, detail = diagnostic, output = stdout;
        tx.executeWithoutResult(status -> {
            var row = submissions.lockById(job.id()).orElseThrow();
            if (!"RUNNING".equals(row.getVerdict())) return;
            if (job.customRun()) row.finishRun(outcome, detail, output);
            else row.finish(outcome, detail);
            signal(row);
        });
    }
    private void signal(JudgeSubmission row) {
        events.publishEvent(new com.example.coalawebbackend.api.notification.realtime.JudgeProgressSignal(row.getUser().getId()));
    }
    @Transactional(readOnly = true)
    public Object submission(String id, User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        var row = submissions.ownedDetail(id, actor.getId())
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        // 본인 제출 상세에서만 제출한 코드를 돌려준다. 목록(history)에는 담지 않는다.
        var view = new java.util.LinkedHashMap<>(submissionView(row));
        if ("RUN".equals(row.getExecutionMode())) {
            view.put("executionMode", "RUN");
            view.put("stdout", new String(Base64.getDecoder().decode(row.getStdoutBase64()), StandardCharsets.UTF_8));
        }
        view.put("source", row.getSource());
        return view;
    }
    @Transactional
    public Object history(User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        var now = LocalDateTime.now(ZoneOffset.UTC); submissions.expireAbandoned(now.minusMinutes(3), now);
        return submissions.history(actor.getId(), PageRequest.of(0, 50)).stream().map(this::submissionView).toList();
    }
    private Map<String, Object> submissionView(JudgeSubmission row) {
        var result = submissionView(row.getId(), row.getProblem().getId(), row.getProblem().getTitle(), row.getLanguage(),
                row.getVerdict(), row.getDiagnostic(), row.getStage(), row.getCompletedCases(), row.getTotalCases(),
                row.getVersion(), row.getCreatedAt(), row.getFinishedAt());
        if (row.customRun()) { result.put("executionMode", "RUN"); result.put("stdout", row.getStdout()); }
        return result;
    }
    private Map<String, Object> submissionView(JudgeSubmissionRepository.Summary row) {
        return submissionView(row.getId(), row.getProblemId(), row.getTitle(), row.getLanguage(),
                row.getVerdict(), row.getDiagnostic(), row.getStage(), row.getCompletedCases(), row.getTotalCases(),
                row.getVersion(), row.getCreatedAt(), row.getFinishedAt());
    }
    private Map<String, Object> submissionView(String id, String problemId, String title, String language,
            String verdict, String diagnostic, String stage, int completedCases, int totalCases, long version,
            LocalDateTime createdAt, LocalDateTime finishedAt) {
        return map("id", id, "problemId", problemId, "title", title, "language", language,
                "verdict", verdict, "diagnostic", diagnostic, "stage", stage,
                "completedCases", completedCases, "totalCases", totalCases,
                "progress", totalCases == 0 ? 0 : completedCases * 100 / totalCases,
                "version", version, "createdAt", createdAt, "finishedAt", finishedAt);
    }
}
