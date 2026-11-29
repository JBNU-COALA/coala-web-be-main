package com.example.coalawebbackend.api.user.dto;

import jakarta.validation.constraints.AssertTrue;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record SignupConsents(
        @NotNull @AssertTrue Boolean termsAccepted,
        @NotNull @AssertTrue Boolean requiredPrivacyAccepted,
        @NotNull Boolean optionalPrivacyAccepted,
        @NotBlank @Size(max = 80) String documentVersion
) {}
