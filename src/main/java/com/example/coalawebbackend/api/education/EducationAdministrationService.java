package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.EducationSupport.map;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.entity.*;
import com.example.coalawebbackend.domain.moderation.service.*;
import com.example.coalawebbackend.domain.user.entity.User;
import java.time.*;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional(readOnly = true)
public class EducationAdministrationService {
    private final PermissionService permissions;
    private final EducationSolveRepository solves;
    private final EducationSubmissionRepository submissions;
    private final EducationProgressRepository progress;
    private final EducationInstanceRepository instances;
    private final EducationRuntime runtime;
    private final EducationRuntimeOperations operations;
    private final EducationJson json;
    private final AdminAuditService audit;
    public Object learners(User actor) {
        permissions.assertModerator(actor);
        var rows = new LinkedHashMap<Long, Map<String, Object>>();
        for (var row : submissions.findAll()) { var entry = learner(rows, row.getUser()); entry.put("submissions", (int) entry.get("submissions") + 1); }
        for (var row : solves.findAll()) { var entry = learner(rows, row.getUser()); entry.put("solved", (int) entry.get("solved") + 1); entry.put("points", (int) entry.get("points") + row.getPoints()); }
        for (var row : progress.findAll()) if (row.isCompleted()) { var entry = learner(rows, row.getUser()); entry.put("completedLessons", (int) entry.get("completedLessons") + 1); }
        return rows.values().stream().sorted(Comparator.comparingInt((Map<String, Object> row) -> (int) row.get("points")).reversed()).toList();
    }
    private Map<String, Object> learner(Map<Long, Map<String, Object>> rows, User user) {
        return rows.computeIfAbsent(user.getId(), ignored -> map("userId", user.getId(), "nickname", EducationLearningService.displayName(user), "submissions", 0, "solved", 0, "points", 0, "completedLessons", 0));
    }
    public Object instances(User actor) {
        permissions.assertModerator(actor);
        var now = LocalDateTime.now(ZoneOffset.UTC);
        return instances.findByStatusAndExpiresAtAfter("ACTIVE", now).stream().map(row -> map("id", row.getId(), "userId", row.getUser().getId(),
                "nickname", EducationLearningService.displayName(row.getUser()), "challengeId", row.getChallenge().getId(), "expiresAt", row.getExpiresAt(), "instance", json.object(row.getDetailsJson()))).toList();
    }
    public Object runtime(User actor) {
        permissions.assertModerator(actor);
        if (!runtime.configured()) return Map.of("configured", false, "available", false);
        try { var data = runtime.call("health", 0, "", Map.of()); return Map.of("configured", true, "available", true, "dryRun", Boolean.TRUE.equals(data.get("dry_run")), "challenges", data.getOrDefault("challenges", 0)); }
        catch (Exception error) { return Map.of("configured", true, "available", false); }
    }
    @Transactional(propagation = Propagation.NOT_SUPPORTED)
    public Object stop(String id, User actor) {
        permissions.assertModerator(actor);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        Long owner = instances.findOwnerIdById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        return operations.execute(owner, reservation -> {
            String challengeId = reservation.transaction(() -> {
                var row = instances.findById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
                return "ACTIVE".equals(row.getStatus()) && row.getExpiresAt().isAfter(LocalDateTime.now(ZoneOffset.UTC))
                        ? row.getChallenge().getId() : null;
            });
            if (challengeId != null) runtime.call("stop", owner, challengeId, Map.of());
            return reservation.transaction(() -> {
                var row = instances.findById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
                row.stop();
                audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.STOP_EDUCATION_INSTANCE, id);
                return Map.of("ok", true);
            });
        });
    }
}
