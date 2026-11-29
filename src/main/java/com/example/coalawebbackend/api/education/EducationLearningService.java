package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationCatalogService.*;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.*;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional(readOnly = true)
public class EducationLearningService {
    private final EducationCatalogService catalog;
    private final EducationSubmissionRepository submissions;
    private final EducationSolveRepository solves;
    private final EducationProgressRepository progress;
    private final EducationInstanceRepository instances;
    private final EducationAssetRepository assets;
    private final SanctionPolicyService sanctions;
    private final PasswordEncoder passwords;
    private final EducationRuntime runtime;
    private final EducationJson json;
    private final EntityManager em;

    private User participant(User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        sanctions.assertCanWritePost(actor);
        return em.find(User.class, actor.getId(), LockModeType.PESSIMISTIC_WRITE);
    }

    @Transactional
    public Map<String, Object> submit(EducationDtos.Submission input, User actor) {
        User learner = participant(actor);
        var challenge = catalog.challengeEntity(input.challengeId(), false);
        LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
        if (submissions.countByUser_IdAndCreatedAtAfter(actor.getId(), now.minusMinutes(1)) >= 30) throw new CustomException(ErrorCode.RATE_LIMITED);
        boolean already = solves.existsByUser_IdAndChallenge_Id(actor.getId(), challenge.getId());
        boolean correct;
        if (already) correct = true;
        else if ("static".equals(challenge.getChallengeType())) correct = passwords.matches(answerDigest(input.flag().trim()), challenge.getAnswerHash());
        else {
            Object result = runtime.call("verify", actor.getId(), challenge.getId(), Map.of("flag", input.flag().trim())).get("correct");
            if (!(result instanceof Boolean value)) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
            correct = value;
        }
        submissions.save(new EducationSubmission(learner, challenge, correct, now));
        if (correct && !already) solves.saveAndFlush(new EducationSolve(learner, challenge, now));
        return map("ok", true, "correct", correct, "solved", correct, "already_solved", already);
    }

    public List<Map<String, Object>> submissions(User actor) {
        return submissions.findTop100ByUser_IdOrderByIdDesc(actor.getId()).stream().map(row -> map("id", row.getId(),
                "challengeId", row.getChallenge().getId(), "correct", row.isCorrect(), "createdAt", row.getCreatedAt())).toList();
    }

    @Transactional
    public Map<String, Object> updateProgress(String courseId, String lessonId, boolean completed, User actor) {
        User learner = participant(actor);
        var course = catalog.courseEntity(courseId, false);
        require(json.weeks(course.getWeeksJson()).stream().anyMatch(week -> week.id().equals(lessonId)));
        var row = progress.findByUser_IdAndCourse_IdAndLessonId(actor.getId(), courseId, lessonId)
                .orElseGet(() -> new EducationProgress(learner, course, lessonId));
        row.update(completed, LocalDateTime.now(ZoneOffset.UTC));
        progress.saveAndFlush(row);
        return map("courseId", courseId, "lessonId", lessonId, "completed", row.isCompleted());
    }

    public Map<String, Object> scoreboard() {
        var grouped = new LinkedHashMap<Long, List<EducationSolve>>();
        for (var solve : solves.findAll()) grouped.computeIfAbsent(solve.getUser().getId(), ignored -> new ArrayList<>()).add(solve);
        var entries = new ArrayList<Map<String, Object>>();
        grouped.forEach((userId, rows) -> entries.add(map("userId", userId, "username", displayName(rows.getFirst().getUser()),
                "points", rows.stream().mapToInt(EducationSolve::getPoints).sum(), "solved", rows.size())));
        entries.sort(Comparator.<Map<String, Object>>comparingInt(row -> (Integer) row.get("points")).reversed()
                .thenComparing(Comparator.comparingInt((Map<String, Object> row) -> (Integer) row.get("solved")).reversed())
                .thenComparingLong(row -> (Long) row.get("userId")));
        for (int i = 0; i < entries.size(); i++) entries.get(i).put("rank", i + 1);
        return map("scoreboard", entries);
    }

    static String displayName(User user) { return user.getNickname() == null || user.getNickname().isBlank() ? "학습자 " + user.getId() : user.getNickname(); }

    @Transactional
    public Map<String, Object> launch(String id, User actor) {
        User learner = participant(actor);
        var challenge = catalog.challengeEntity(id, false);
        require("dynamic".equals(challenge.getChallengeType()));
        reconcileInstances(learner);
        var active = instances.findByUser_IdAndStatusAndExpiresAtAfter(actor.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC));
        if (active.stream().anyMatch(row -> !row.getChallenge().getId().equals(id))) throw new CustomException(ErrorCode.EDUCATION_INSTANCE_LIMIT);
        var response = runtime.call("launch", actor.getId(), id, Map.of());
        var validated = EducationInstanceContract.validate(id, response.get("instance"));
        var row = instances.findByUser_IdAndChallenge_Id(actor.getId(), id).orElseGet(() -> new EducationInstance(learner, challenge));
        row.update(json.write(validated.details()), validated.expiry()); instances.saveAndFlush(row);
        return map("instance", json.object(row.getDetailsJson()));
    }

    @Transactional
    public Map<String, Object> stop(String id, User actor) {
        User learner = participant(actor);
        catalog.challengeEntity(id, false);
        reconcileInstances(learner);
        var row = instances.findByUser_IdAndChallenge_Id(actor.getId(), id);
        if (row.isPresent() && "ACTIVE".equals(row.get().getStatus())) {
            runtime.call("stop", actor.getId(), id, Map.of()); row.get().stop();
        }
        return map("ok", true);
    }

    @Transactional
    public Map<String, Object> instances(User actor) {
        User learner = em.find(User.class, actor.getId(), LockModeType.PESSIMISTIC_WRITE);
        reconcileInstances(learner);
        return map("instances", instances.findByUser_IdAndStatusAndExpiresAtAfter(actor.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC))
                .stream().map(row -> json.object(row.getDetailsJson())).toList());
    }

    private void reconcileInstances(User learner) {
        if (!runtime.configured()) return;
        Object result = runtime.call("instances", learner.getId(), "", Map.of()).get("instances");
        if (!(result instanceof List<?> live) || live.size() > 2) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        Set<String> present = new HashSet<>();
        for (Object item : live) {
            if (!(item instanceof Map<?, ?> details) || !(details.get("challenge_id") instanceof String id)) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
            var validated = EducationInstanceContract.validate(id, item);
            var challenge = catalog.challengeEntity(id, false);
            var row = instances.findByUser_IdAndChallenge_Id(learner.getId(), id).orElseGet(() -> new EducationInstance(learner, challenge));
            row.update(json.write(validated.details()), validated.expiry());
            instances.save(row); present.add(id);
        }
        for (var row : instances.findByUser_IdAndStatusAndExpiresAtAfter(learner.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC))) {
            if (!present.contains(row.getChallenge().getId())) row.stop();
        }
    }

    public byte[] file(String id, String name) {
        require(safeFileName(name));
        var challenge = catalog.challengeEntity(id, false);
        Object files = json.object(challenge.getDetailsJson()).get("files");
        require(files instanceof List<?> list && list.stream().anyMatch(item -> item instanceof Map<?, ?> file && name.equals(file.get("name"))));
        return assets.findByChallenge_IdAndName(id, name).map(EducationAsset::getContents).orElseGet(() -> runtime.file(id, name));
    }
}
