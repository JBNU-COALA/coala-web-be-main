package com.example.coalawebbackend.api.admin.controller;

import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.persistence.EntityManager;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/operations") @Transactional(readOnly = true)
public class AdminOperationsController {
    private final UserService users;
    private final PermissionService permissions;
    private final EntityManager em;
    @GetMapping public Object summary(@AuthenticationPrincipal String id) {
        permissions.assertModerator(users.findById(id));
        var names = Map.ofEntries(Map.entry("members", "User"), Map.entry("boards", "Board"), Map.entry("posts", "Post"),
                Map.entry("archives", "ArchiveItem"), Map.entry("groups", "StudyGroup"), Map.entry("records", "StudyRecord"),
                Map.entry("subjects", "EducationSubject"), Map.entry("courses", "EducationCourse"), Map.entry("challenges", "EducationChallenge"),
                Map.entry("assets", "EducationAsset"), Map.entry("reviews", "EmploymentReview"), Map.entry("comments", "Comment"));
        var counts = new LinkedHashMap<String, Object>();
        var entities = em.getMetamodel().getEntities();
        names.forEach((key, name) -> counts.put(key, entities.stream().filter(entity -> entity.getName().equals(name)).findFirst()
                .map(entity -> em.createQuery("select count(e) from " + entity.getName() + " e", Long.class).getSingleResult()).orElse(null)));
        return Map.of("counts", counts, "checkedAt", java.time.Instant.now().toString());
    }
}
