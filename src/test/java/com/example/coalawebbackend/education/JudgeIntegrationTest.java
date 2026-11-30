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
    @Autowired jakarta.persistence.EntityManager em;
    @Autowired org.springframework.transaction.PlatformTransactionManager transactions;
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
        new org.springframework.transaction.support.TransactionTemplate(transactions).executeWithoutResult(status -> {
            if (em.find(JudgeQueueGate.class, 1L) == null) em.persist(new JudgeQueueGate());
        });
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
        verify(runtime, never()).submitProgress(anyLong(), anyString(), anyMap(), any());
        assertThat(submissions.count()).isZero();
    }
    @Test void persistsVerdictAndKeepsHistoryPrivate() {
        when(runtime.submitProgress(anyLong(), anyString(), anyMap(), any())).thenReturn(Map.of("verdict", "ACCEPTED"));
        var result = (Map<?, ?>) judge.submit(new JudgeDtos.Submission("test-sum", "python", "print(5)"), learner);
        assertThat(result.get("verdict")).isEqualTo("QUEUED");
        verify(runtime, never()).submitProgress(anyLong(), anyString(), anyMap(), any());
        judge.processNext();
        result = (Map<?, ?>) judge.submission((String) result.get("id"), learner);
        assertThat(result.get("verdict")).isEqualTo("ACCEPTED");
        assertThat(result.get("progress")).isEqualTo(100);
        String id = (String) result.get("id");
        assertThatThrownBy(() -> judge.submission(id, other)).isInstanceOf(CustomException.class);
        assertThat((List<?>) judge.history(learner)).hasSize(1);
        assertThat((List<?>) judge.history(other)).isEmpty();
        // 본인 제출 단건 조회에만 제출 코드를 담고, 목록에는 담지 않는다. 다른 사용자는 위에서 조회 자체가 막힌다.
        assertThat(result.get("source")).isEqualTo("print(5)");
        assertThat(result.keySet().stream().map(Object::toString)).doesNotContain("tests", "stdout");
        var listed = (Map<?, ?>) ((List<?>) judge.history(learner)).get(0);
        assertThat(listed.keySet().stream().map(Object::toString)).doesNotContain("source", "tests", "stdout");
    }
    @Test void engineFailuresRemainSystemErrorsNotWrongAnswers() {
        when(runtime.submitProgress(anyLong(), anyString(), anyMap(), any())).thenThrow(new IllegalStateException("engine offline"));
        var result = (Map<?, ?>) judge.submit(new JudgeDtos.Submission("test-sum", "cpp17", "int main(){}"), learner);
        judge.processNext();
        result = (Map<?, ?>) judge.submission((String) result.get("id"), learner);
        assertThat(result.get("verdict")).isEqualTo("SYSTEM_ERROR");
        assertThat(submissions.count()).isEqualTo(1);
    }
    @Test void persistsRealCaseProgressAndDoesNotTurnEarlyFailureInto100Percent() {
        judge.save("two-cases", new JudgeDtos.ProblemInput("two", "statement", List.of(new JudgeDtos.Case("x", "y")),
                List.of(new JudgeDtos.Case("private1", "answer1"), new JudgeDtos.Case("private2", "answer2")), true, null), admin);
        var queued = (Map<?, ?>) judge.submit(new JudgeDtos.Submission("two-cases", "python", "print(5)"), learner);
        String id = (String) queued.get("id");
        assertThatThrownBy(() -> judge.submit(new JudgeDtos.Submission("two-cases", "python", "print(6)"), learner))
                .isInstanceOf(CustomException.class);
        when(runtime.submitProgress(anyLong(), anyString(), anyMap(), any())).thenAnswer(call -> {
            java.util.function.IntConsumer progress = call.getArgument(3);
            progress.accept(1);
            var current = (Map<?, ?>) judge.submission(id, learner);
            assertThat(current.get("completedCases")).isEqualTo(1);
            assertThat(current.get("progress")).isEqualTo(50);
            assertThat(current.get("stage")).isEqualTo("TESTING");
            return Map.of("verdict", "WRONG_ANSWER");
        });
        judge.processNext();
        var done = (Map<?, ?>) judge.submission(id, learner);
        assertThat(done.get("verdict")).isEqualTo("WRONG_ANSWER");
        assertThat(done.get("progress")).isEqualTo(50);
        judge.processNext();
        verify(runtime, times(1)).submitProgress(anyLong(), anyString(), anyMap(), any());
    }
    @Test void submitApiReturnsAcceptedBeforeExecuting() throws Exception {
        mvc.perform(post("/api/education/algorithms/submit").header("Authorization", "Bearer " + token(learner))
                .contentType("application/json").content("{\"problemId\":\"test-sum\",\"language\":\"python\",\"source\":\"print(5)\"}"))
                .andExpect(status().isAccepted()).andExpect(jsonPath("$.verdict").value("QUEUED"));
        verify(runtime, never()).submitProgress(anyLong(), anyString(), anyMap(), any());
    }
    @Test void onlyOnePodClaimsWorkUntilTheRunningSubmissionFinishes() throws Exception {
        judge.submit(new JudgeDtos.Submission("test-sum", "python", "print(5)"), learner);
        judge.submit(new JudgeDtos.Submission("test-sum", "python", "print(5)"), other);
        var started = new java.util.concurrent.CountDownLatch(1);
        var release = new java.util.concurrent.CountDownLatch(1);
        when(runtime.submitProgress(anyLong(), anyString(), anyMap(), any())).thenAnswer(call -> {
            started.countDown();
            if (!release.await(5, java.util.concurrent.TimeUnit.SECONDS)) throw new IllegalStateException("test timed out");
            return Map.of("verdict", "ACCEPTED");
        });
        try (var workers = java.util.concurrent.Executors.newFixedThreadPool(2)) {
            var first = workers.submit(judge::processNext);
            assertThat(started.await(3, java.util.concurrent.TimeUnit.SECONDS)).isTrue();
            workers.submit(judge::processNext).get(3, java.util.concurrent.TimeUnit.SECONDS);
            verify(runtime, times(1)).submitProgress(anyLong(), anyString(), anyMap(), any());
            release.countDown(); first.get(3, java.util.concurrent.TimeUnit.SECONDS);
            judge.processNext();
            verify(runtime, times(2)).submitProgress(anyLong(), anyString(), anyMap(), any());
        } finally { release.countDown(); }
    }
}
