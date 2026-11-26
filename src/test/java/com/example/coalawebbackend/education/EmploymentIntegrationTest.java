package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.employment.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.*;
import com.example.coalawebbackend.domain.employment.*;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest(properties = "app.cors.allowed-origins=http://127.0.0.1:3001") @AutoConfigureMockMvc
class EmploymentIntegrationTest {
    @Autowired EmploymentService service;
    @Autowired EmploymentReviewRepository reviews;
    @Autowired EmploymentOptionRepository options;
    @Autowired UserRepository users;
    @Autowired MockMvc mvc;
    @Autowired JwtTokenProvider tokens;
    @MockitoBean LogoutTokenStore logoutTokens;
    private final ObjectMapper mapper = new ObjectMapper().findAndRegisterModules();
    User admin, owner, other;
    @BeforeEach void setup() {
        reviews.deleteAll(); options.deleteAll();
        admin = user(UserRole.STAFF, true); owner = user(UserRole.USER, true); other = user(UserRole.USER, true);
        service.saveOption("industry-it", new EmploymentDtos.OptionInput("INDUSTRY", "IT", 0, true, null), admin);
        service.saveOption("role-backend", new EmploymentDtos.OptionInput("ROLE", "Backend", 0, true, null), admin);
    }
    User user(UserRole role, boolean verified) {
        String id = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(id + "@example.invalid").password("test-only")
                .name("Private real name").nickname("Reviewer-" + id.substring(0, 8)).githubId(id).studentId(id.substring(0, 18))
                .department("CS").academicStatus(AcademicStatus.ENROLLED).role(role).verified(verified).build());
    }
    EmploymentDtos.ReviewInput input(String outcome, Long version) {
        return new EmploymentDtos.ReviewInput("  Example   Corp  ", "industry-it", "role-backend", outcome, "FINAL", 2026, "Interview experience", "# My experience", version);
    }
    String token(User user) { return tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_" + user.getRole()), 60000); }
    @Test void persistsAndFiltersBothOutcomesWithoutLeakingPersonalData() throws Exception {
        var accepted = service.save(null, input("ACCEPTED", null), owner);
        service.save(null, input("REJECTED", null), other);
        assertThat(reviews.count()).isEqualTo(2);
        assertThat(service.list("ACCEPTED", "industry-it", "role-backend", "Example Corp", "experience", 0, null).get("totalElements")).isEqualTo(1L);
        assertThat(service.list("REJECTED", null, null, null, null, 0, null).get("totalElements")).isEqualTo(1L);
        mvc.perform(get("/api/employment/reviews/" + accepted.get("id")))
                .andExpect(status().isOk()).andExpect(jsonPath("$.canManage").value(false)).andExpect(jsonPath("$.company").value("Example Corp"));
        assertThat(mapper.valueToTree(service.detail((Long) accepted.get("id"), null)).toString()).doesNotContain("Private real name", owner.getEmail(), "password");
        assertThat(service.options(false, null).get("companies")).isEqualTo(List.of("Example Corp"));
    }
    @Test void requiresLoginVerificationAndCorrectTaxonomy() throws Exception {
        mvc.perform(post("/api/employment/reviews").contentType(MediaType.APPLICATION_JSON).content(mapper.writeValueAsString(input("ACCEPTED", null)))).andExpect(status().isUnauthorized());
        mvc.perform(post("/api/employment/reviews").header("Authorization", "Bearer " + token(owner)).contentType(MediaType.APPLICATION_JSON)
                .content("{\"outcome\":\"UNKNOWN\"}")).andExpect(status().isBadRequest());
        assertThatThrownBy(() -> service.save(null, input("ACCEPTED", null), user(UserRole.USER, false))).isInstanceOf(CustomException.class);
        var invalid = new EmploymentDtos.ReviewInput("Company", "role-backend", "role-backend", "ACCEPTED", "FINAL", 2026, "Title", "Content", null);
        assertThatThrownBy(() -> service.save(null, invalid, owner)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> service.saveOption("new-role", new EmploymentDtos.OptionInput("ROLE", "Test", 1, true, null), owner)).isInstanceOf(CustomException.class);
        assertThat(reviews.count()).isZero();
    }
    @Test void acceptsAllowedBrowserWritesAndRejectsUntrustedOrigins() throws Exception {
        mvc.perform(post("/api/employment/reviews").header("Origin", "http://127.0.0.1:3001")
                .header("Authorization", "Bearer " + token(owner)).contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(input("REJECTED", null)))).andExpect(status().isOk())
                .andExpect(header().string("Access-Control-Allow-Origin", "http://127.0.0.1:3001"));
        mvc.perform(post("/api/employment/reviews").header("Origin", "https://untrusted.example.invalid")
                .header("Authorization", "Bearer " + token(owner)).contentType(MediaType.APPLICATION_JSON)
                .content(mapper.writeValueAsString(input("ACCEPTED", null)))).andExpect(status().isForbidden());
        assertThat(reviews.count()).isEqualTo(1);
    }
    @Test void ownerAndModeratorCanManageButOtherUsersCannotAndStaleEditsConflict() {
        var saved = service.save(null, input("ACCEPTED", null), owner);
        long id = (Long) saved.get("id"); Long version = (Long) saved.get("version");
        assertThatThrownBy(() -> service.save(id, input("REJECTED", version), other)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> service.delete(id, other)).isInstanceOf(CustomException.class);
        service.save(id, input("REJECTED", version), owner);
        assertThatThrownBy(() -> service.save(id, input("ACCEPTED", version), owner)).isInstanceOf(CustomException.class);
        service.delete(id, admin);
        assertThat(reviews.count()).isZero();
    }
    @Test void unpublishedOptionsRemainReadableOnOldReviewsButAreNotAvailableForNewOnes() {
        var saved = service.save(null, input("ACCEPTED", null), owner);
        var option = options.findById("role-backend").orElseThrow();
        service.saveOption(option.getId(), new EmploymentDtos.OptionInput("ROLE", "Backend", 0, false, option.getVersion()), admin);
        assertThat((List<?>) service.options(false, null).get("options")).hasSize(1);
        assertThatThrownBy(() -> service.save(null, input("ACCEPTED", null), owner)).isInstanceOf(CustomException.class);
        service.save((Long) saved.get("id"), input("REJECTED", (Long) saved.get("version")), owner);
    }
}
