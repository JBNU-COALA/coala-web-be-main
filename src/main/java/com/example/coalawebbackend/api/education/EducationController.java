package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import java.nio.charset.StandardCharsets;
import java.util.*;
import lombok.RequiredArgsConstructor;
import org.springframework.http.*;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/education")
public class EducationController {
    private final EducationCatalogService catalog;
    private final EducationLearningService learning;
    private final UserService users;
    private User actor(String id) { return id == null || "anonymousUser".equals(id) ? null : users.findById(id); }
    @ModelAttribute
    void noCache(HttpServletResponse response) { response.setHeader("Cache-Control", "private, no-store"); }

    @GetMapping("/subjects")
    public Object subjects(@AuthenticationPrincipal String userId) { return catalog.subjects(actor(userId), false); }
    @GetMapping("/subjects/{subjectId}/courses")
    public Object courses(@PathVariable String subjectId, @AuthenticationPrincipal String userId) { return catalog.courses(subjectId, actor(userId), false); }
    @GetMapping("/courses/{id}")
    public Object course(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.course(id, actor(userId), false); }
    @PutMapping("/courses/{id}/progress/{lessonId}")
    public Object progress(@PathVariable String id, @PathVariable String lessonId, @RequestBody EducationDtos.ProgressInput input, @AuthenticationPrincipal String userId) {
        return learning.updateProgress(id, lessonId, input.completed(), actor(userId));
    }
    @GetMapping("/hacking/challenges")
    public Object challenges(@AuthenticationPrincipal String userId) {
        var rows = catalog.challenges(actor(userId), false); return Map.of("challenges", rows, "count", rows.size());
    }
    @GetMapping("/hacking/challenges/{id}")
    public Object challenge(@PathVariable String id, @AuthenticationPrincipal String userId) { return catalog.challenge(id, actor(userId), false); }
    @GetMapping("/hacking/curriculum")
    public Object curriculum(@AuthenticationPrincipal String userId) { return catalog.curriculum(actor(userId)); }
    @GetMapping("/hacking/scoreboard")
    public Object scoreboard() { return learning.scoreboard(); }
    @PostMapping("/hacking/submit")
    public Object submit(@Valid @RequestBody EducationDtos.Submission input, @AuthenticationPrincipal String userId) { return learning.submit(input, actor(userId)); }
    @GetMapping("/hacking/submissions")
    public Object submissions(@AuthenticationPrincipal String userId) { return learning.submissions(actor(userId)); }
    @GetMapping("/hacking/instances")
    public Object instances(@AuthenticationPrincipal String userId) { return learning.instances(actor(userId)); }
    @PostMapping("/hacking/launch/{id}")
    public Object launch(@PathVariable String id, @AuthenticationPrincipal String userId) { return learning.launch(id, actor(userId)); }
    @PostMapping("/hacking/stop/{id}")
    public Object stop(@PathVariable String id, @AuthenticationPrincipal String userId) { return learning.stop(id, actor(userId)); }
    @GetMapping("/hacking/files/{id}/{*name}")
    public ResponseEntity<byte[]> file(@PathVariable String id, @PathVariable String name) {
        String path = name.startsWith("/") ? name.substring(1) : name;
        return ResponseEntity.ok().contentType(MediaType.APPLICATION_OCTET_STREAM)
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment().filename(path.substring(path.lastIndexOf('/') + 1), StandardCharsets.UTF_8).build().toString())
                .header("X-Content-Type-Options", "nosniff").body(learning.file(id, path));
    }
}
