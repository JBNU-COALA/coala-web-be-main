package com.example.coalawebbackend.user;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.coalawebbackend.api.auth.service.EmailVerificationService;
import com.example.coalawebbackend.api.user.dto.SignupConsents;
import com.example.coalawebbackend.api.user.dto.UserCreateRequest;
import com.example.coalawebbackend.api.user.facade.UserFacade;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.ratelimit.RateLimitService;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.Gender;
import com.example.coalawebbackend.domain.user.entity.UserConsent;
import com.example.coalawebbackend.domain.user.repository.UserConsentRepository;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class SignupConsentIntegrationTest {
    @Autowired UserFacade facade;
    @Autowired UserRepository users;
    @Autowired UserConsentRepository consents;
    @Autowired MockMvc mvc;
    @MockitoBean EmailVerificationService verification;
    @MockitoBean RateLimitService rateLimit;
    private final ObjectMapper mapper = new ObjectMapper();
    private static final String VERSION = "2026-11-29-draft-2";

    UserCreateRequest request(SignupConsents agreement) {
        String key = UUID.randomUUID().toString().replace("-", "");
        String studentId = Long.toString(Math.abs(UUID.randomUUID().getMostSignificantBits())).substring(0, 12);
        return UserCreateRequest.builder().email(key + "@jbnu.ac.kr").password("Test-password!123")
                .name("동의 테스트").gender(Gender.PREFER_NOT_TO_SAY).studentId(studentId)
                .grade(3).githubId(key).academicStatus(AcademicStatus.ENROLLED)
                .lab("비동의 시 저장 금지").linkedinUrl("https://www.linkedin.com/in/" + key)
                .consents(agreement).build();
    }

    @Test void signupStoresThreeDecisionsWithServerTimeAndDiscardsUnconsentedFields() throws Exception {
        var request = request(new SignupConsents(true, true, false, VERSION));
        Instant before = Instant.now();
        mvc.perform(post("/api/auth/signup").contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(request))).andExpect(status().isCreated());
        var user = users.findByEmail(request.getEmail()).orElseThrow();
        assertThat(user.getLab()).isNull();
        assertThat(user.getLinkedinUrl()).isNull();
        var rows = consents.findByUserIdOrderByIdAsc(user.getId());
        assertThat(rows).hasSize(3);
        assertThat(rows).extracting(UserConsent::getConsentType).containsExactly(
                UserConsent.Type.TERMS_OF_SERVICE, UserConsent.Type.REQUIRED_PRIVACY, UserConsent.Type.OPTIONAL_PRIVACY);
        assertThat(rows).extracting(UserConsent::isAccepted).containsExactly(true, true, false);
        assertThat(rows).allSatisfy(row -> {
            assertThat(row.getDocumentVersion()).isEqualTo(VERSION);
            assertThat(row.getRecordedAt()).isBetween(before, Instant.now());
        });
        assertThat(rows.getFirst().getAgreedAt()).isEqualTo(rows.getFirst().getRecordedAt());
        assertThat(rows.getLast().getAgreedAt()).isNull();
    }

    @Test void optionalAcceptancePersistsBothFieldsAndItsAgreement() {
        var request = request(new SignupConsents(true, true, true, VERSION));
        facade.createUser(request);
        var user = users.findByEmail(request.getEmail()).orElseThrow();
        assertThat(user.getLab()).isEqualTo(request.getLab());
        assertThat(user.getLinkedinUrl()).isEqualTo(request.getLinkedinUrl());
        assertThat(consents.findByUserIdOrderByIdAsc(user.getId())).allMatch(UserConsent::isAccepted);
    }

    @Test void missingOrRejectedRequiredConsentCannotCreateAnAccountEvenOutsideController() {
        for (SignupConsents decision : new SignupConsents[]{null,
                new SignupConsents(false, true, false, VERSION),
                new SignupConsents(true, false, false, VERSION),
                new SignupConsents(null, true, false, VERSION),
                new SignupConsents(true, true, null, VERSION)}) {
            var request = request(decision);
            assertThatThrownBy(() -> facade.createUser(request)).isInstanceOf(CustomException.class);
            assertThat(users.findByEmail(request.getEmail())).isEmpty();
        }
        verifyNoInteractions(verification);
    }

    @Test void endpointRejectsMissingConsentAndStaleDocumentVersions() throws Exception {
        var missing = request(null);
        mvc.perform(post("/api/auth/signup").contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(missing))).andExpect(status().isBadRequest());
        var falseRequired = request(new SignupConsents(false, true, false, VERSION));
        mvc.perform(post("/api/auth/signup").contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(falseRequired))).andExpect(status().isBadRequest());
        var stale = request(new SignupConsents(true, true, false, "old-version"));
        mvc.perform(post("/api/auth/signup").contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(stale))).andExpect(status().isConflict());
        assertThat(users.findByEmail(stale.getEmail())).isEmpty();
        verifyNoInteractions(verification);
    }

    @Test void failedSignupRollsBackBothAccountAndConsentHistory() {
        var request = request(new SignupConsents(true, true, false, VERSION));
        long countBefore = consents.count();
        doThrow(new IllegalStateException("test delivery failure")).when(verification).issue(any());
        assertThatThrownBy(() -> facade.createUser(request)).isInstanceOf(IllegalStateException.class);
        assertThat(users.findByEmail(request.getEmail())).isEmpty();
        assertThat(consents.count()).isEqualTo(countBefore);
    }
}
