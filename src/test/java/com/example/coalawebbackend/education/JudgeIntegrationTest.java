package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import com.example.coalawebbackend.api.education.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.jwt.*;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest @AutoConfigureMockMvc
class JudgeIntegrationTest {
    @Autowired JudgeService judge;
    @Autowired JudgeProblemRepository problems;
    @Autowired JudgeSubmissionRepository submissions;
    @Autowired UserRepository users;
    @Autowired MockMvc mvc;
    @Autowired JwtTokenProvider tokens;
    @MockitoBean LogoutTokenStore logoutTokens;
    @MockitoBean JudgeRuntime runtime;
    User admin, learner, other;
    @BeforeEach void setup() {
        submissions.deleteAll(); problems.deleteAll();
        admin = user(UserRole.STAFF, true); learner = user(UserRole.USER, true); other = user(UserRole.USER, true);
        when(runtime.configured()).thenReturn(true);
        judge.save("test-sum", problem(true), admin);
    }
    User user(UserRole role, boolean verified) {
        String id = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(id + "@example.invalid").password("not-a-login-password")
                .name("Fixture").nickname("learner-" + id.substring(0, 8)).githubId(id).studentId(id.substring(0, 18))
                .department("CS").academicStatus(AcademicStatus.ENROLLED).role(role).verified(verified).build());
    }
    JudgeDtos.ProblemInput problem(boolean published) {
        return new JudgeDtos.ProblemInput("Test sum", "Add the numbers.", List.of(new JudgeDtos.Case("2 3", "5")),
                List.of(new JudgeDtos.Case("fixture-input", "fixture-private-answer")), published, null);
    }
    String token(User user) { return tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_" + user.getRole()), 60000); }
    @Test void publicProblemsNeverContainPrivateTestcases() throws Exception {
        judge.save("draft", problem(false), admin);
        var response = mvc.perform(get("/api/education/algorithms/problems/test-sum")).andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        assertThat(response).contains("Test sum").doesNotContain("fixture-input", "fixture-private-answer", "testsJson");
        mvc.perform(get("/api/education/algorithms/problems/draft")).andExpect(status().isNotFound());
        mvc.perform(get("/api/admin/education/judge/problems").header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
    }
    @Test void rejectsUnverifiedUsersBeforeSendingCodeToTheEngine() {
        assertThatThrownBy(() -> judge.submit(new JudgeDtos.Submission("test-sum", "python", "print(5)"), user(UserRole.USER, false))).isInstanceOf(CustomException.class);
        verify(runtime, never()).submit(anyLong(), anyString(), anyMap());
        assertThat(submissions.count()).isZero();
    }
    @Test void persistsVerdictAndKeepsHistoryPrivate() {
        when(runtime.submit(anyLong(), anyString(), anyMap())).thenReturn(Map.of("verdict", "ACCEPTED"));
        var result = (Map<?, ?>) judge.submit(new JudgeDtos.Submission("test-sum", "python", "print(5)"), learner);
        assertThat(result.get("verdict")).isEqualTo("ACCEPTED");
        assertThat((List<?>) judge.history(learner)).hasSize(1);
        assertThat((List<?>) judge.history(other)).isEmpty();
        assertThat(result.keySet().stream().map(Object::toString)).doesNotContain("source", "tests", "stdout");
    }
    @Test void engineFailuresRemainSystemErrorsNotWrongAnswers() {
        when(runtime.submit(anyLong(), anyString(), anyMap())).thenThrow(new IllegalStateException("engine offline"));
        var result = (Map<?, ?>) judge.submit(new JudgeDtos.Submission("test-sum", "cpp17", "int main(){}"), learner);
        assertThat(result.get("verdict")).isEqualTo("SYSTEM_ERROR");
        assertThat(submissions.count()).isEqualTo(1);
    }
}
