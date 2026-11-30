package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.domain.moderation.entity.*;
import com.example.coalawebbackend.domain.moderation.service.AdminAuditService;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/education") @org.springframework.transaction.annotation.Transactional
public class EducationAdminController {
    private final EducationCatalogService catalog;
    private final UserService users;
    private final EducationSeedService seed;
    private final EducationAssetService assets;
    private final EducationAdministrationService administration;
    private final AdminAuditService audit;
    @GetMapping("/seed") public Object seed(@AuthenticationPrincipal String userId) { return seed.status(users.findById(userId)); }
    @PostMapping("/seed") public Object install(@AuthenticationPrincipal String userId) {
        var actor = users.findById(userId); var result = seed.install(actor);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.IMPORT_EDUCATION, "school-ctf-20261126"); return result;
    }
    @GetMapping("/learners") public Object learners(@AuthenticationPrincipal String userId) { return administration.learners(users.findById(userId)); }
    @GetMapping("/instances") public Object instances(@AuthenticationPrincipal String userId) { return administration.instances(users.findById(userId)); }
    @GetMapping("/runtime") public Object runtime(@AuthenticationPrincipal String userId) { return administration.runtime(users.findById(userId)); }
    @org.springframework.transaction.annotation.Transactional(propagation = org.springframework.transaction.annotation.Propagation.NOT_SUPPORTED)
    @PostMapping("/instances/{id}/stop") public Object stop(@PathVariable String id, @AuthenticationPrincipal String userId) { return administration.stop(id, users.findById(userId)); }
    @PostMapping("/challenges/{id}/files") public Object upload(@PathVariable String id, @RequestParam String name, @RequestParam Long version,
            @RequestParam MultipartFile file, @AuthenticationPrincipal String userId) {
        var actor = users.findById(userId); var result = assets.upload(id, name, version, file, actor);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPLOAD_EDUCATION_FILE, id + "/" + name); return result;
    }
    @GetMapping("/subjects")
    public Object subjects(@AuthenticationPrincipal String userId) { return catalog.subjects(users.findById(userId), true); }
    @PutMapping("/subjects/{id}")
    public Object subject(@PathVariable String id, @Valid @RequestBody EducationDtos.SubjectInput input, @AuthenticationPrincipal String userId) {
        var actor = users.findById(userId); var result = catalog.saveSubject(id, input, actor);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPDATE_EDUCATION, "subject:" + id); return result;
    }
    @GetMapping("/subjects/{subjectId}/courses")
    public Object courses(@PathVariable String subjectId, @AuthenticationPrincipal String userId) { return catalog.courses(subjectId, users.findById(userId), true); }
    @GetMapping("/courses/{id}")
    public Object course(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.course(id, users.findById(userId), true); }
    @PutMapping("/courses/{id}")
    public Object course(@PathVariable String id, @Valid @RequestBody EducationDtos.CourseInput input, @AuthenticationPrincipal String userId) {
        var actor = users.findById(userId); var result = catalog.saveCourse(id, input, actor);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPDATE_EDUCATION, "course:" + id); return result;
    }
    @GetMapping("/challenges")
    public Object challenges(@AuthenticationPrincipal String userId) { return catalog.challenges(users.findById(userId), true); }
    @GetMapping("/challenges/{id}")
    public Object challenge(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.challenge(id, users.findById(userId), true); }
    @PutMapping("/challenges/{id}")
    public Object challenge(@PathVariable String id, @Valid @RequestBody EducationDtos.ChallengeInput input, @AuthenticationPrincipal String userId) {
        var actor = users.findById(userId); var result = catalog.saveChallenge(id, input, actor);
        audit.operation(actor, AdminAuditTargetType.EDUCATION, AdminActionType.UPDATE_EDUCATION, "challenge:" + id); return result;
    }
    @PostMapping("/import")
    public Object importBundle(@Valid @RequestBody EducationDtos.ImportBundle input, @AuthenticationPrincipal String userId) {
        return catalog.importBundle(input, users.findById(userId));
    }
}
