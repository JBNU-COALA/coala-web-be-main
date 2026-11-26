package com.example.coalawebbackend.api.employment;

import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/employment")
public class EmploymentController {
    private final EmploymentService service;
    private final UserService users;
    private User actor(String id) { return id == null || "anonymousUser".equals(id) ? null : users.findById(id); }
    @ModelAttribute void noCache(HttpServletResponse response) { response.setHeader("Cache-Control", "private, no-store"); }
    @GetMapping("/options") public Object options() { return service.options(false, null); }
    @GetMapping("/reviews") public Object list(@RequestParam(required = false) String outcome,
            @RequestParam(required = false) String industry, @RequestParam(required = false) String role,
            @RequestParam(required = false) String company, @RequestParam(required = false) String q,
            @RequestParam(defaultValue = "0") int page, @AuthenticationPrincipal String userId) {
        return service.list(outcome, industry, role, company, q, page, actor(userId));
    }
    @GetMapping("/reviews/{id}") public Object detail(@PathVariable long id, @AuthenticationPrincipal String userId) { return service.detail(id, actor(userId)); }
    @PostMapping("/reviews") public Object create(@Valid @RequestBody EmploymentDtos.ReviewInput input, @AuthenticationPrincipal String userId) { return service.save(null, input, actor(userId)); }
    @PutMapping("/reviews/{id}") public Object update(@PathVariable long id, @Valid @RequestBody EmploymentDtos.ReviewInput input, @AuthenticationPrincipal String userId) { return service.save(id, input, actor(userId)); }
    @DeleteMapping("/reviews/{id}") public void delete(@PathVariable long id, @AuthenticationPrincipal String userId) { service.delete(id, actor(userId)); }
}
