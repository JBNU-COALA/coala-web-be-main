package com.example.coalawebbackend.domain.user.service;

import com.example.coalawebbackend.api.user.dto.SignupConsents;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.user.entity.UserConsent;
import com.example.coalawebbackend.domain.user.repository.UserConsentRepository;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.time.Instant;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class SignupConsentService {
    private final UserConsentRepository repository;
    private final UserRepository users;

    @Value("${app.consent.policy-version:2026-11-29-draft-2}")
    private String policyVersion;

    public record Status(String documentVersion, boolean consentRequired) {}

    @Transactional(readOnly = true)
    public Status status(Long userId) {
        return new Status(policyVersion, !hasRequiredConsent(userId));
    }

    @Transactional(readOnly = true)
    public boolean hasRequiredConsent(Long userId) {
        return matches(userId, UserConsent.Type.TERMS_OF_SERVICE, true)
                && matches(userId, UserConsent.Type.REQUIRED_PRIVACY, true);
    }

    private boolean matches(Long userId, UserConsent.Type type, boolean accepted) {
        return repository.findFirstByUserIdAndConsentTypeOrderByIdDesc(userId, type)
                .filter(row -> row.getDocumentVersion().equals(policyVersion) && row.isAccepted() == accepted).isPresent();
    }

    @Transactional
    public void reconfirm(Long userId, SignupConsents consents) {
        validate(consents);
        var user = users.findByIdForUpdate(userId).orElseThrow(() -> new CustomException(ErrorCode.USER_NOT_FOUND));
        if (!consents.optionalPrivacyAccepted()) user.clearOptionalProfile();
        if (!hasRequiredConsent(userId) || !matches(userId, UserConsent.Type.OPTIONAL_PRIVACY, consents.optionalPrivacyAccepted())) {
            record(userId, consents);
        }
    }

    public void validate(SignupConsents consents) {
        if (consents == null || !Boolean.TRUE.equals(consents.termsAccepted())
                || !Boolean.TRUE.equals(consents.requiredPrivacyAccepted()) || consents.optionalPrivacyAccepted() == null) {
            throw new CustomException(ErrorCode.SIGNUP_CONSENT_REQUIRED);
        }
        if (!policyVersion.equals(consents.documentVersion())) {
            throw new CustomException(ErrorCode.CONSENT_VERSION_MISMATCH);
        }
    }

    @Transactional(propagation = Propagation.MANDATORY)
    public void record(Long userId, SignupConsents consents) {
        validate(consents);
        Instant now = Instant.now();
        repository.saveAllAndFlush(List.of(
                new UserConsent(userId, UserConsent.Type.TERMS_OF_SERVICE, policyVersion, true, now),
                new UserConsent(userId, UserConsent.Type.REQUIRED_PRIVACY, policyVersion, true, now),
                new UserConsent(userId, UserConsent.Type.OPTIONAL_PRIVACY, policyVersion, consents.optionalPrivacyAccepted(), now)));
    }
}
