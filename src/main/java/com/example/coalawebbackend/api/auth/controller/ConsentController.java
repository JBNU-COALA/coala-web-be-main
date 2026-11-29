package com.example.coalawebbackend.api.auth.controller;

import com.example.coalawebbackend.api.user.dto.SignupConsents;
import com.example.coalawebbackend.domain.user.service.SignupConsentService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/auth/consents")
@RequiredArgsConstructor
public class ConsentController {
    private final SignupConsentService consents;

    @GetMapping
    public SignupConsentService.Status status(@AuthenticationPrincipal String userId) {
        return consents.status(Long.valueOf(userId));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void reconfirm(@AuthenticationPrincipal String userId, @Valid @RequestBody SignupConsents request) {
        consents.reconfirm(Long.valueOf(userId), request);
    }
}
