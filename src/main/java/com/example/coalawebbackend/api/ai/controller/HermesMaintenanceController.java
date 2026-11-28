package com.example.coalawebbackend.api.ai.controller;

import com.example.coalawebbackend.api.ai.service.HermesContentSnapshot;
import com.example.coalawebbackend.api.ai.service.HermesMaintenanceService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/admin/ai-maintenance")
public class HermesMaintenanceController {
    private final HermesMaintenanceService maintenance;
    private final HermesContentSnapshot snapshots;
    private final PermissionService permissions;
    private final UserService users;

    @ExceptionHandler(IllegalArgumentException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public Object invalidProposal() {
        return Map.of("error", "검수 대상·내용·근거가 바뀌었거나 허용되지 않은 관리 작업입니다.");
    }

    @GetMapping("/reviews")
    public Object reviews(@AuthenticationPrincipal String userId,
            @RequestParam(defaultValue = "PENDING") String status, @RequestParam(defaultValue = "0") int page) {
        return maintenance.list(users.findById(userId), status, page);
    }

    @PostMapping("/refresh")
    public Object refresh(@AuthenticationPrincipal String userId) {
        permissions.assertModerator(users.findById(userId));
        int imported = maintenance.importReviews(); snapshots.export(); maintenance.exportReceipts();
        return Map.of("imported", imported);
    }

    @PostMapping("/reviews/{id}/decision")
    public Object decide(@AuthenticationPrincipal String userId, @PathVariable String id,
            @Valid @RequestBody Decision body, HttpServletRequest request) {
        var result = maintenance.decide(users.findById(userId), id, body.action(), body.expectedHash(), body.reason(), request);
        maintenance.exportReceipts();
        return result;
    }

    public record Decision(@NotBlank @Pattern(regexp = "DISMISS|HIDE|REPLY|CORRECT") String action,
            @NotBlank @Pattern(regexp = "[a-f0-9]{64}") String expectedHash,
            @NotBlank @Size(min = 3, max = 500) String reason) {}
}
