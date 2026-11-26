package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/education")
public class EducationAdminController {
    private final EducationCatalogService catalog;
    private final UserService users;
    @GetMapping("/subjects")
    public Object subjects(@AuthenticationPrincipal String userId) { return catalog.subjects(users.findById(userId), true); }
    @PutMapping("/subjects/{id}")
    public Object subject(@PathVariable String id, @Valid @RequestBody EducationDtos.SubjectInput input, @AuthenticationPrincipal String userId) {
        return catalog.saveSubject(id, input, users.findById(userId));
    }
    @GetMapping("/subjects/{subjectId}/courses")
    public Object courses(@PathVariable String subjectId, @AuthenticationPrincipal String userId) { return catalog.courses(subjectId, users.findById(userId), true); }
    @GetMapping("/courses/{id}")
    public Object course(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.course(id, users.findById(userId), true); }
    @PutMapping("/courses/{id}")
    public Object course(@PathVariable String id, @Valid @RequestBody EducationDtos.CourseInput input, @AuthenticationPrincipal String userId) {
        return catalog.saveCourse(id, input, users.findById(userId));
    }
    @GetMapping("/challenges")
    public Object challenges(@AuthenticationPrincipal String userId) { return catalog.challenges(users.findById(userId), true); }
    @GetMapping("/challenges/{id}")
    public Object challenge(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.challenge(id, users.findById(userId), true); }
    @PutMapping("/challenges/{id}")
    public Object challenge(@PathVariable String id, @Valid @RequestBody EducationDtos.ChallengeInput input, @AuthenticationPrincipal String userId) {
        return catalog.saveChallenge(id, input, users.findById(userId));
    }
    @PostMapping("/import")
    public Object importBundle(@Valid @RequestBody EducationDtos.ImportBundle input, @AuthenticationPrincipal String userId) {
        return catalog.importBundle(input, users.findById(userId));
    }
}
