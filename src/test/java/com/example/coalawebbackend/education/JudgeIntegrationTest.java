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
import org.springframework.jdbc.core.JdbcTemplate;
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
    @Autowired JdbcTemplate jdbc;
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
                List.of(new JudgeDtos.Case("fixture-input", "fixture-private-answer")), published, null, null, null);
    }
    String token(User user) { return tokens.createToken(user.getId().toString(), Map.of("role", "ROLE_" + user.getRole()), 60000); }
    @Test void publicProblemsNeverContainPrivateTestcases() throws Exception {
        judge.save("draft", problem(false), admin);
        var response = mvc.perform(get("/api/education/algorithms/problems/test-sum")).andExpect(status().isOk()).andReturn().getResponse().getContentAsString();
        assertThat(response).contains("Test sum").doesNotContain("fixture-input", "fixture-private-answer", "testsJson");
        mvc.perform(get("/api/education/algorithms/problems/draft")).andExpect(status().isNotFound());
        mvc.perform(get("/api/admin/education/judge/problems").header("Authorization", "Bearer " + token(learner))).andExpect(status().isForbidden());
    }
    @Test void customRunsShareTheQueueButNeverCountAsSolvedOrExposePrivateTests() {
        when(runtime.run(anyLong(), anyString(), anyMap())).thenAnswer(call -> {
            Map<?, ?> payload = call.getArgument(2);
            assertThat(payload.get("input")).isEqualTo("4 7\n");
            assertThat(payload.keySet().stream().map(Object::toString)).containsExactlyInAnyOrder("language", "source", "input");
            return Map.of("verdict", "OK", "stdout", "11\n");
        });
        var queued = (Map<?, ?>) judge.run(new JudgeDtos.Run("test-sum", "python", "print(input())", "4 7\n"), learner);
        assertThat(queued.get("verdict")).isEqualTo("QUEUED");
        String id = (String) queued.get("id");
        assertThat(submissions.findById(id).orElseThrow().getTestsJson()).isEqualTo("{}");
        assertThatThrownBy(() -> judge.submit(new JudgeDtos.Submission("test-sum", "python", "pass"), learner)).isInstanceOf(CustomException.class);
        judge.processNext();
        var done = (Map<?, ?>) judge.submission(id, learner);
        assertThat(done.get("verdict")).isEqualTo("OK");
        assertThat(done.get("stdout")).isEqualTo("11\n");
        assertThat(done.get("progress")).isEqualTo(100);
        assertThat(submissions.acceptedProblemIds(learner.getId())).isEmpty();
        assertThat((List<?>) judge.history(learner)).isEmpty();
        assertThatThrownBy(() -> judge.submission(id, other)).isInstanceOf(CustomException.class);
        verify(runtime, never()).submitProgress(anyLong(), anyString(), anyMap(), any());
    }
    @Test void rejectsInvalidRunsAndTreatsUnexpectedEngineResultsAsSystemErrors() {
        assertThatThrownBy(() -> judge.run(new JudgeDtos.Run("test-sum", "python", "pass", "가".repeat(11000)), learner)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> judge.run(new JudgeDtos.Run("test-sum", "python", "pass\u0000", ""), learner)).isInstanceOf(CustomException.class);
        assertThatThrownBy(() -> judge.run(new JudgeDtos.Run("test-sum", "python", "pass", ""), user(UserRole.USER, false))).isInstanceOf(CustomException.class);
        when(runtime.run(anyLong(), anyString(), anyMap())).thenReturn(Map.of("verdict", "ACCEPTED", "stdout", "private"));
        var queued = (Map<?, ?>) judge.run(new JudgeDtos.Run("test-sum", "python", "pass", ""), learner);
        judge.processNext();
        var done = (Map<?, ?>) judge.submission((String) queued.get("id"), learner);
        assertThat(done.get("verdict")).isEqualTo("SYSTEM_ERROR");
        assertThat(done.get("stdout")).isEqualTo("");
        assertThat(submissions.acceptedProblemIds(learner.getId())).isEmpty();
    }
    @Test void preservesControlCharactersAndUnicodeInCustomInputAndOutput() {
        String value = "한글\u0000\n  \t";
        when(runtime.run(anyLong(), anyString(), anyMap())).thenAnswer(call -> {
            assertThat(((Map<?, ?>) call.getArgument(2)).get("input")).isEqualTo(value);
            return Map.of("verdict", "OK", "stdout", value);
        });
        var queued = (Map<?, ?>) judge.run(new JudgeDtos.Run("test-sum", "python", "print(input())", value), learner);
        judge.processNext();
        var result = (Map<?, ?>) judge.submission((String) queued.get("id"), learner);
        assertThat(result.get("stdout")).isEqualTo(value);
        var row = submissions.findById((String) queued.get("id")).orElseThrow();
        assertThat(row.getStdinBase64()).doesNotContain("\u0000");
        assertThat(row.getStdoutBase64()).doesNotContain("\u0000");
    }
    @Test void runEndpointAcceptsEmptyInputButRequiresAuthenticationAndSupportedLanguage() throws Exception {
        String endpoint = "/api/education/algorithms/run";
        String input = "{\"problemId\":\"test-sum\",\"language\":\"python\",\"source\":\"print(5)\",\"input\":\"\"}";
        mvc.perform(post(endpoint).contentType("application/json").content(input)).andExpect(status().isUnauthorized());
        mvc.perform(post(endpoint).header("Authorization", "Bearer " + token(learner)).contentType("application/json")
                .content(input.replace("python", "shell"))).andExpect(status().isBadRequest());
        mvc.perform(post(endpoint).header("Authorization", "Bearer " + token(learner)).contentType("application/json").content(input))
                .andExpect(status().isAccepted()).andExpect(jsonPath("$.executionMode").value("RUN"));
        verify(runtime, never()).run(anyLong(), anyString(), anyMap());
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
                List.of(new JudgeDtos.Case("private1", "answer1"), new JudgeDtos.Case("private2", "answer2")), true, null, null, null), admin);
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
    @Test void showsCurriculumProgressOnlyForTheOwnerOfAcceptedSubmissions() throws Exception {
        jdbc.update("insert into judge_tracks(id, title, description, sort_order) values ('sequences', 'Sequences', 'Practice sequences', 1)");
        jdbc.update("insert into judge_concepts(id, title, kind) values ('scan', 'Scan', 'ALGORITHM'), ('array', 'Array', 'DATA_STRUCTURE')");
        var input = problem(true);
        var learning = new JudgeDtos.LearningInput("sequences", 15, "Track state", "Keep the last value", "Scan once.");
        judge.save("sequence", new JudgeDtos.ProblemInput(input.title(), input.statement(), input.samples(), input.tests(),
                true, null, learning, List.of("scan", "array")), admin);
        when(runtime.submitProgress(anyLong(), anyString(), anyMap(), any())).thenReturn(Map.of("verdict", "ACCEPTED"));
        judge.submit(new JudgeDtos.Submission("sequence", "python", "print(5)"), learner);
        judge.processNext();
        judge.submit(new JudgeDtos.Submission("sequence", "python", "print(5)"), learner);
        judge.processNext();

        String list = "/api/education/algorithms/problems";
        mvc.perform(get(list).header("Authorization", "Bearer " + token(learner)))
                .andExpect(status().isOk()).andExpect(header().string("Cache-Control", "private, no-store"))
                .andExpect(jsonPath("$.tracks[0].title").value("Sequences"))
                .andExpect(jsonPath("$.problems[0].level").value(15))
                .andExpect(jsonPath("$.problems[0].difficulty.tier").value("ADVANCED"))
                .andExpect(jsonPath("$.problems[0].difficulty.stage").value(5))
                .andExpect(jsonPath("$.problems[0].conceptIds.length()").value(2))
                .andExpect(jsonPath("$.problems[0].solved").value(true))
                .andExpect(jsonPath("$.problems[1].trackId").isEmpty())
                .andExpect(jsonPath("$.problems[0].tests").doesNotExist());
        mvc.perform(get(list).header("Authorization", "Bearer " + token(other)))
                .andExpect(status().isOk()).andExpect(jsonPath("$.problems[0].solved").value(false));
        mvc.perform(get(list)).andExpect(status().isOk()).andExpect(jsonPath("$.problems[0].solved").value(false));
        mvc.perform(get(list + "/sequence")).andExpect(status().isOk())
                .andExpect(jsonPath("$.learning.hint").value("Keep the last value"))
                .andExpect(jsonPath("$.concepts[0].kind").value("ALGORITHM"))
                .andExpect(jsonPath("$.concepts[1].kind").value("DATA_STRUCTURE"))
                .andExpect(jsonPath("$.tests").doesNotExist());
    }

    @Test void canClassifyFreePracticeWithoutChangingItsDifficulty() {
        jdbc.update("insert into judge_concepts(id, title, kind) values ('walk', 'Walk', 'ALGORITHM')");
        var input = problem(true);
        var view = (Map<?, ?>) judge.save("walk", new JudgeDtos.ProblemInput(input.title(), input.statement(),
                input.samples(), input.tests(), true, null, null, List.of("walk")), admin);
        assertThat(view.get("learning")).isNull();
        assertThat((List<?>) view.get("concepts")).hasSize(1);
        assertThatThrownBy(() -> judge.save("invalid", new JudgeDtos.ProblemInput(input.title(), input.statement(),
                input.samples(), input.tests(), true, null, null, List.of("missing")), admin))
                .isInstanceOf(CustomException.class);
        assertThat(problems.existsById("invalid")).isFalse();
    }
}
