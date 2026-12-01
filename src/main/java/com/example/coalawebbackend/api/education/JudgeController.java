package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.*;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/education/algorithms")
public class JudgeController {
    private final JudgeService judge;
    private final JudgeRuntime runtime;
    private final UserService users;
    @ModelAttribute void noCache(HttpServletResponse response) { response.setHeader("Cache-Control", "private, no-store"); }
    @GetMapping("/problems") public Object problems(@AuthenticationPrincipal String userId) {
        return judge.problems(userId == null || "anonymousUser".equals(userId) ? null : users.findById(userId));
    }
    @GetMapping("/problems/{id}") public Object problem(@PathVariable String id) { return judge.problem(id); }
    @PostMapping("/submit") @ResponseStatus(HttpStatus.ACCEPTED) public Object submit(@Valid @RequestBody JudgeDtos.Submission input, @AuthenticationPrincipal String userId) {
        return judge.submit(input, users.findById(userId));
    }
    @GetMapping("/submissions/{id}") public Object submission(@PathVariable String id, @AuthenticationPrincipal String userId) {
        return judge.submission(id, users.findById(userId));
    }
    @PostMapping("/run") @ResponseStatus(HttpStatus.ACCEPTED) public Object run(@Valid @RequestBody JudgeDtos.Run input, @AuthenticationPrincipal String userId) {
        return judge.run(input, users.findById(userId));
    }
    @GetMapping("/submissions") public Object history(@AuthenticationPrincipal String userId) { return judge.history(users.findById(userId)); }
    @GetMapping("/source.tar.gz") public ResponseEntity<byte[]> source() {
        return ResponseEntity.ok().contentType(MediaType.APPLICATION_OCTET_STREAM)
                .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=coala-oj-source.tar.gz")
                .header("X-Content-Type-Options", "nosniff").body(runtime.source());
    }
}
