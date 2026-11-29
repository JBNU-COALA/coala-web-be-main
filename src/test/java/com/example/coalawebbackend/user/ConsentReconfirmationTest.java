package com.example.coalawebbackend.user;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.auth.dto.LoginRequest;
import com.example.coalawebbackend.api.auth.facade.AuthFacade;
import com.example.coalawebbackend.api.auth.service.EmailVerificationService;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.common.jwt.RefreshTokenStore;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserConsentRepository;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class ConsentReconfirmationTest {
    @Autowired UserRepository users;
    @Autowired UserConsentRepository consents;
    @Autowired AuthFacade auth;
    @Autowired PasswordEncoder encoder;
    @Autowired MockMvc mvc;
    @MockitoBean LogoutTokenStore blacklist;
    @MockitoBean RefreshTokenStore refresh;
    @MockitoBean EmailVerificationService verification;

    User legacyUser() {
        String key = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(key + "@jbnu.ac.kr").password(encoder.encode("password123!"))
                .name("기존 회원").githubId(key).studentId(key.substring(0, 18)).department("CS")
                .academicStatus(AcademicStatus.ENROLLED).verified(true).lab("legacy lab")
                .linkedinUrl("https://www.linkedin.com/in/" + key).role(UserRole.USER).build());
    }

    @Test void legacyLoginRequiresRealConsentAndUnlocksOnlyAfterItIsRecorded() throws Exception {
        User user = legacyUser();
        var login = auth.login(new LoginRequest(user.getEmail(), "password123!"));
        assertThat(login.consentRequired()).isTrue();
        assertThat(consents.findByUserIdOrderByIdAsc(user.getId())).isEmpty();
        String bearer = "Bearer " + login.accessToken();
        mvc.perform(get("/api/users/me/account").header("Authorization", bearer))
                .andExpect(status().isForbidden()).andExpect(jsonPath("errorCode").value("CONSENT_REQUIRED"));
        mvc.perform(get("/api/auth/consents").header("Authorization", bearer))
                .andExpect(status().isOk()).andExpect(jsonPath("consentRequired").value(true));
        String decision = """
                {"termsAccepted":true,"requiredPrivacyAccepted":true,"optionalPrivacyAccepted":false,
                 "documentVersion":"2026-11-29-draft-2"}
                """;
        for (int i = 0; i < 2; i++) {
            mvc.perform(post("/api/auth/consents").header("Authorization", bearer)
                    .contentType(MediaType.APPLICATION_JSON).content(decision)).andExpect(status().isNoContent());
        }
        assertThat(consents.findByUserIdOrderByIdAsc(user.getId())).hasSize(3);
        var stored = users.findById(user.getId()).orElseThrow();
        assertThat(stored.getLab()).isNull();
        assertThat(stored.getLinkedinUrl()).isNull();
        mvc.perform(get("/api/users/me/account").header("Authorization", bearer)).andExpect(status().isOk());
        assertThat(auth.login(new LoginRequest(user.getEmail(), "password123!")).consentRequired()).isFalse();
    }

    @Test void rejectedOrOutdatedReconfirmationDoesNotInventConsentOrClearProfile() throws Exception {
        User user = legacyUser();
        String bearer = "Bearer " + auth.login(new LoginRequest(user.getEmail(), "password123!")).accessToken();
        mvc.perform(post("/api/auth/consents").header("Authorization", bearer).contentType(MediaType.APPLICATION_JSON)
                .content("{\"termsAccepted\":false,\"requiredPrivacyAccepted\":true,\"optionalPrivacyAccepted\":false,\"documentVersion\":\"2026-11-29-draft-2\"}"))
                .andExpect(status().isBadRequest());
        mvc.perform(post("/api/auth/consents").header("Authorization", bearer).contentType(MediaType.APPLICATION_JSON)
                .content("{\"termsAccepted\":true,\"requiredPrivacyAccepted\":true,\"optionalPrivacyAccepted\":false,\"documentVersion\":\"old\"}"))
                .andExpect(status().isConflict());
        assertThat(consents.findByUserIdOrderByIdAsc(user.getId())).isEmpty();
        assertThat(users.findById(user.getId()).orElseThrow().getLab()).isEqualTo("legacy lab");
    }

    @Test void anonymousClientsCannotReadOrSubmitAnotherMembersConsent() throws Exception {
        mvc.perform(get("/api/auth/consents")).andExpect(status().isUnauthorized());
        mvc.perform(post("/api/auth/consents").contentType(MediaType.APPLICATION_JSON).content("{}"))
                .andExpect(status().isUnauthorized());
    }
}
