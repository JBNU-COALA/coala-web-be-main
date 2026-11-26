package com.example.coalawebbackend.api.employment;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/employment")
public class EmploymentAdminController {
    private final EmploymentService service;
    private final UserService users;
    @GetMapping("/options") public Object options(@AuthenticationPrincipal String id) { return service.options(true, users.findById(id)); }
    @PutMapping("/options/{optionId}") public Object save(@PathVariable String optionId, @Valid @RequestBody EmploymentDtos.OptionInput input,
            @AuthenticationPrincipal String id) { return service.saveOption(optionId, input, users.findById(id)); }
}
