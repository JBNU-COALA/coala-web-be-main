package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationSupport.*;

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
import org.springframework.transaction.annotation.Propagation;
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
    private final EducationRuntimeOperations operations;
    private final EducationJson json;
    private final EntityManager em;
    private final com.example.coalawebbackend.domain.user.service.HiddenAccountPolicy hiddenAccounts;

    private User participant(User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        sanctions.assertCanWritePost(actor);
        return em.find(User.class, actor.getId(), LockModeType.PESSIMISTIC_WRITE);
    }

    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public Map<String, Object> submit(EducationDtos.Submission input, User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        return operations.execute(actor.getId(), reservation -> {
            var prepared = reservation.transaction(() -> {
                participant(actor);
                var challenge = catalog.challengeEntity(input.challengeId(), false);
                checkSubmissionRate(actor);
                return new SubmissionCheck(challenge.getChallengeType(), challenge.getAnswerHash(), challenge.getVersion(),
                        solves.existsByUser_IdAndChallenge_Id(actor.getId(), challenge.getId()));
            });
            boolean correct;
            if (prepared.already()) correct = true;
            else if ("static".equals(prepared.type())) correct = passwords.matches(answerDigest(input.flag().trim()), prepared.hash());
            else {
                Object result = runtime.call("verify", actor.getId(), input.challengeId(), Map.of("flag", input.flag().trim())).get("correct");
                if (!(result instanceof Boolean value)) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
                correct = value;
            }
            return reservation.transaction(() -> {
                User learner = participant(actor);
                var challenge = catalog.challengeEntity(input.challengeId(), false);
                if (!Objects.equals(challenge.getVersion(), prepared.version())) throw new CustomException(ErrorCode.EDUCATION_CONFLICT);
                LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);
                boolean already = solves.existsByUser_IdAndChallenge_Id(actor.getId(), challenge.getId());
                submissions.save(new EducationSubmission(learner, challenge, correct, now));
                if (correct && !already) solves.saveAndFlush(new EducationSolve(learner, challenge, now));
                return map("ok", true, "correct", correct, "solved", correct, "already_solved", already);
            });
        });
    }

    private record SubmissionCheck(String type, String hash, Long version, boolean already) {}

    private void checkSubmissionRate(User actor) {
        if (submissions.countByUser_IdAndCreatedAtAfter(actor.getId(), LocalDateTime.now(ZoneOffset.UTC).minusMinutes(1)) >= 30) {
            throw new CustomException(ErrorCode.RATE_LIMITED);
        }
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
        for (var solve : solves.findAll()) if (!hiddenAccounts.isHidden(solve.getUser())) grouped.computeIfAbsent(solve.getUser().getId(), ignored -> new ArrayList<>()).add(solve);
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

    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public Map<String, Object> launch(String id, User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        return operations.execute(actor.getId(), reservation -> {
            reservation.transaction(() -> {
                participant(actor);
                require("dynamic".equals(catalog.challengeEntity(id, false).getChallengeType()));
                return null;
            });
            reconcileInstances(actor, reservation);
            reservation.transaction(() -> {
                var active = instances.findByUser_IdAndStatusAndExpiresAtAfter(actor.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC));
                if (active.stream().anyMatch(row -> !row.getChallenge().getId().equals(id))) {
                    throw new CustomException(ErrorCode.EDUCATION_INSTANCE_LIMIT);
                }
                return null;
            });
            var response = runtime.call("launch", actor.getId(), id, Map.of());
            var validated = EducationInstanceContract.validate(id, response.get("instance"));
            return reservation.transaction(() -> {
                var learner = participant(actor);
                var challenge = catalog.challengeEntity(id, false);
                var row = instances.findByUser_IdAndChallenge_Id(actor.getId(), id).orElseGet(() -> new EducationInstance(learner, challenge));
                row.update(json.write(validated.details()), validated.expiry());
                instances.saveAndFlush(row);
                return map("instance", json.object(row.getDetailsJson()));
            });
        });
    }

    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public Map<String, Object> stop(String id, User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        return operations.execute(actor.getId(), reservation -> {
            reservation.transaction(() -> { participant(actor); catalog.challengeEntity(id, false); return null; });
            reconcileInstances(actor, reservation);
            boolean active = reservation.transaction(() -> instances.findByUser_IdAndChallenge_Id(actor.getId(), id)
                    .map(row -> "ACTIVE".equals(row.getStatus())).orElse(false));
            if (active) {
                runtime.call("stop", actor.getId(), id, Map.of());
                reservation.transaction(() -> { instances.findByUser_IdAndChallenge_Id(actor.getId(), id).ifPresent(EducationInstance::stop); return null; });
            }
            return map("ok", true);
        });
    }

    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public Map<String, Object> instances(User actor) {
        if (actor == null) throw new CustomException(ErrorCode.ACCESS_DENIED);
        return operations.execute(actor.getId(), reservation -> {
            reconcileInstances(actor, reservation);
            return reservation.transaction(() -> map("instances",
                    instances.findByUser_IdAndStatusAndExpiresAtAfter(actor.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC))
                            .stream().map(row -> json.object(row.getDetailsJson())).toList()));
        });
    }

    private void reconcileInstances(User actor, EducationRuntimeOperations.Reservation reservation) {
        if (!runtime.configured()) return;
        Object result = runtime.call("instances", actor.getId(), "", Map.of()).get("instances");
        if (!(result instanceof List<?> live) || live.size() > 2) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        reservation.transaction(() -> {
            var learner = em.find(User.class, actor.getId());
            Set<String> present = new HashSet<>();
            for (Object item : live) {
                if (!(item instanceof Map<?, ?> details) || !(details.get("challenge_id") instanceof String id)) {
                    throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
                }
                var validated = EducationInstanceContract.validate(id, item);
                var challenge = catalog.challengeEntity(id, false);
                var row = instances.findByUser_IdAndChallenge_Id(learner.getId(), id).orElseGet(() -> new EducationInstance(learner, challenge));
                row.update(json.write(validated.details()), validated.expiry());
                instances.save(row); present.add(id);
            }
            for (var row : instances.findByUser_IdAndStatusAndExpiresAtAfter(learner.getId(), "ACTIVE", LocalDateTime.now(ZoneOffset.UTC))) {
                if (!present.contains(row.getChallenge().getId())) row.stop();
            }
            return null;
        });
    }

    public byte[] file(String id, String name) {
        require(safeFileName(name));
        var challenge = catalog.challengeEntity(id, false);
        Object files = json.object(challenge.getDetailsJson()).get("files");
        require(files instanceof List<?> list && list.stream().anyMatch(item -> item instanceof Map<?, ?> file && name.equals(file.get("name"))));
        return assets.findByChallenge_IdAndName(id, name).map(EducationAsset::getContents).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
}
