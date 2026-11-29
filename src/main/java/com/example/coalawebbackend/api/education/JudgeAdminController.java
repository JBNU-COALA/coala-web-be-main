package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/education/judge/problems")
public class JudgeAdminController {
    private final JudgeService judge;
    private final UserService users;
    @ModelAttribute void noCache(HttpServletResponse response) { response.setHeader("Cache-Control", "private, no-store"); }
    @GetMapping public Object list(@AuthenticationPrincipal String userId) { return judge.adminProblems(users.findById(userId)); }
    @PutMapping("/{id}") public Object save(@PathVariable String id, @Valid @RequestBody JudgeDtos.ProblemInput input,
            @AuthenticationPrincipal String userId) { return judge.save(id, input, users.findById(userId)); }
}
