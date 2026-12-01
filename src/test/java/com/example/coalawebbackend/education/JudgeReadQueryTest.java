package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.education.EducationJson;
import com.example.coalawebbackend.api.education.JudgeRuntime;
import com.example.coalawebbackend.api.education.JudgeService;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.JudgeProblem;
import com.example.coalawebbackend.domain.education.JudgeProblemRepository;
import com.example.coalawebbackend.domain.education.JudgeSubmission;
import com.example.coalawebbackend.domain.education.JudgeTrack;
import com.example.coalawebbackend.domain.moderation.service.AdminAuditService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.EntityManager;
import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.hibernate.SessionFactory;
import org.hibernate.resource.jdbc.spi.StatementInspector;
import org.hibernate.stat.Statistics;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@DataJpaTest(showSql = false, properties = {
        "spring.jpa.properties.hibernate.generate_statistics=true",
        "spring.jpa.properties.hibernate.session_factory.statement_inspector=com.example.coalawebbackend.education.JudgeReadQueryTest$SqlCapture"
})
@Import({JudgeService.class, EducationJson.class})
public class JudgeReadQueryTest {
    @Autowired EntityManager em;
    @Autowired JudgeService judge;
    @Autowired JudgeProblemRepository problems;
    @Autowired EducationJson json;
    @MockitoBean PermissionService permissions;
    @MockitoBean SanctionPolicyService sanctions;
    @MockitoBean AdminAuditService audit;
    @MockitoBean JudgeRuntime runtime;
    private User learner;
    private User other;
    private JudgeProblem problem;
    private JudgeSubmission first;
    private Statistics statistics;
    private final LocalDateTime now = LocalDateTime.now(ZoneOffset.UTC);

    public static class SqlCapture implements StatementInspector {
        private static final ThreadLocal<List<String>> SQL = ThreadLocal.withInitial(ArrayList::new);
        @Override public String inspect(String sql) { SQL.get().add(sql); return sql; }
        static void clear() { SQL.get().clear(); }
        static List<String> selects() { return SQL.get().stream().filter(sql -> sql.startsWith("select ")).toList(); }
    }

    @BeforeEach void seed() {
        learner = user("reader");
        other = user("other");
        problem = new JudgeProblem("query-fixture");
        var tests = new ArrayList<Map<String, String>>();
        for (int i = 0; i < 16; i++) tests.add(Map.of("input", "private-input-".repeat(160), "output", "private-answer-".repeat(160)));
        problem.update("Read fixture", "Public statement. ".repeat(1000),
                json.write(Map.of("samples", List.of(Map.of("input", "2 3", "output", "5")))),
                json.write(Map.of("tests", tests)), true);
        em.persist(problem);
        first = submission(learner, now, false);
        resetMeasurements();
    }

    @Test void publicDetailUsesTwoScalarQueriesWithoutReadingPrivateCases() {
        Map<?, ?> result = (Map<?, ?>) judge.problem(problem.getId());
        assertThat(result.get("statement")).isEqualTo(problem.getStatement());
        assertThat(result.get("samples")).isEqualTo(List.of(Map.of("input", "2 3", "output", "5")));
        assertThat(result.get("learning")).isNull();
        assertThat(result.get("concepts")).isEqualTo(List.of());
        assertThat(json.write(result)).doesNotContain("private-input", "private-answer", "testsJson");
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(2);
        assertThat(statistics.getEntityLoadCount()).isZero();
        assertThat(String.join(" ", SqlCapture.selects())).doesNotContain("tests_json");
    }

    @Test void curriculumOrderPlacesFoundationsFirstWithinALevelWithoutSkippingLevels() {
        em.createNativeQuery("insert into judge_tracks(id, title, description, sort_order) values ('ordered-track', 'Ordered track', 'Fixture', 1)")
                .executeUpdate();
        var track = em.getReference(JudgeTrack.class, "ordered-track");
        var previous = em.find(JudgeProblem.class, problem.getId());
        previous.updateLearning(track, 1, "Existing problem", null, null);
        assertThat(previous.getLearningOrder()).isEqualTo(1000);
        var foundation = new JudgeProblem("zzz-foundation");
        foundation.update("Foundation", "Fixture", problem.getSamplesJson(), problem.getTestsJson(), true);
        foundation.updateLearning(track, 1, "Start here", null, null);
        em.persist(foundation);
        var nextLevel = new JudgeProblem("aaa-next-level");
        nextLevel.update("Next level", "Fixture", problem.getSamplesJson(), problem.getTestsJson(), true);
        nextLevel.updateLearning(track, 2, "Continue later", null, null);
        em.persist(nextLevel);
        em.flush();
        em.createQuery("update JudgeProblem p set p.learningOrder = 1 where p.id = :id")
                .setParameter("id", foundation.getId()).executeUpdate();
        em.createQuery("update JudgeProblem p set p.learningOrder = 0 where p.id = :id")
                .setParameter("id", nextLevel.getId()).executeUpdate();
        resetMeasurements();

        assertThat(problems.publishedSummaries()).extracting(JudgeProblemRepository.Summary::getId)
                .containsExactly(foundation.getId(), previous.getId(), nextLevel.getId());
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
        assertThat(statistics.getEntityLoadCount()).isZero();
    }

    @Test void unpublishedProblemIsFilteredBeforeFetchingConcepts() {
        em.createQuery("update JudgeProblem p set p.published = false where p.id = :id")
                .setParameter("id", problem.getId()).executeUpdate();
        resetMeasurements();
        assertThatThrownBy(() -> judge.problem(problem.getId())).isInstanceOfSatisfying(CustomException.class,
                error -> assertThat(error.getErrorCode()).isEqualTo(ErrorCode.RESOURCE_NOT_FOUND));
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
        assertThat(statistics.getEntityLoadCount()).isZero();
    }

    @Test void ownedDetailKeepsSourceAndProgressInOneQueryWithoutPrivateSnapshots() {
        Map<?, ?> result = (Map<?, ?>) judge.submission(first.getId(), learner);
        assertThat(result.get("source")).isEqualTo(first.getSource());
        assertThat(result.get("title")).isEqualTo(problem.getTitle());
        assertThat(result.get("progress")).isEqualTo(100);
        assertThat(result.get("verdict")).isEqualTo("ACCEPTED");
        assertThat(result.containsKey("stdout")).isFalse();
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
        assertThat(statistics.getEntityLoadCount()).isZero();
        assertThat(SqlCapture.selects()).hasSize(1);
        assertThat(SqlCapture.selects().getFirst()).contains("user_id").doesNotContain("tests_json", "stdin_base64", "statement", "samples_json");
    }

    @Test void foreignSubmissionIsFilteredInSqlWithoutLoadingAnyEntity() {
        assertThatThrownBy(() -> judge.submission(first.getId(), other)).isInstanceOfSatisfying(CustomException.class,
                error -> assertThat(error.getErrorCode()).isEqualTo(ErrorCode.RESOURCE_NOT_FOUND));
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
        assertThat(statistics.getEntityLoadCount()).isZero();
        assertThat(SqlCapture.selects().getFirst()).contains("user_id").doesNotContain("tests_json");
    }

    @Test void customRunDetailStillDecodesUnicodeAndControlCharacters() {
        var run = submission(em.getReference(User.class, learner.getId()), now.plusSeconds(1), true);
        resetMeasurements();
        Map<?, ?> result = (Map<?, ?>) judge.submission(run.getId(), learner);
        assertThat(result.get("executionMode")).isEqualTo("RUN");
        assertThat(result.get("stdout")).isEqualTo("한글\u0000\n\t");
        assertThat(result.get("source")).isEqualTo(run.getSource());
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
        assertThat(statistics.getEntityLoadCount()).isZero();
    }

    @Test void fiftyItemHistoryAvoidsLargePayloadAndPreservesLimitOrderingAndIsolation() {
        User owner = em.getReference(User.class, learner.getId());
        JudgeSubmission newest = first;
        for (int i = 1; i < 55; i++) newest = submission(owner, now.plusSeconds(i), false);
        submission(owner, now.plusSeconds(100), true);
        submission(em.getReference(User.class, other.getId()), now.plusSeconds(101), false);
        resetMeasurements();

        // The previous entity graph selected both copies of the private tests and every source.
        long beforeStart = System.nanoTime();
        var baseline = em.createQuery("select s from JudgeSubmission s join fetch s.problem where s.user.id = :userId and s.executionMode = 'SUBMIT' order by s.createdAt desc", JudgeSubmission.class)
                .setParameter("userId", learner.getId()).setMaxResults(50).getResultList();
        long beforeNanos = System.nanoTime() - beforeStart;
        assertThat(baseline).hasSize(50);
        long beforeEntities = statistics.getEntityLoadCount();
        long omittedBytes = baseline.stream().mapToLong(row -> bytes(row.getSource()) + bytes(row.getTestsJson())
                + bytes(row.getProblem().getTestsJson()) + bytes(row.getProblem().getStatement())
                + bytes(row.getProblem().getSamplesJson())).sum();
        assertThat(beforeEntities).isEqualTo(51);
        assertThat(omittedBytes).isGreaterThan(6_000_000);
        resetMeasurements();

        long afterStart = System.nanoTime();
        List<?> result = (List<?>) judge.history(learner);
        long afterNanos = System.nanoTime() - afterStart;
        assertThat(result).hasSize(50);
        assertThat(((Map<?, ?>) result.getFirst()).get("id")).isEqualTo(newest.getId());
        for (Object item : result) {
            Map<?, ?> row = (Map<?, ?>) item;
            assertThat(row.get("verdict")).isEqualTo("ACCEPTED");
            assertThat(row.get("progress")).isEqualTo(100);
            assertThat(row.keySet().stream().map(Object::toString)).doesNotContain("source", "tests", "stdout", "executionMode");
        }
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(2); // abandoned-work update + bounded select
        assertThat(statistics.getEntityLoadCount()).isZero();
        assertThat(SqlCapture.selects()).hasSize(1);
        assertThat(SqlCapture.selects().getFirst()).doesNotContain("tests_json", "source", "statement", "samples_json", "stdin_base64", "stdout_base64");
        System.out.printf("Judge history fixture: rows=%d, entity loads=%d -> %d, excluded selected text bytes=%d, response bytes=%d, single-run elapsed ms=%.2f -> %.2f%n",
                result.size(), beforeEntities, statistics.getEntityLoadCount(), omittedBytes, bytes(json.write(result)), beforeNanos / 1_000_000.0, afterNanos / 1_000_000.0);
    }

    private User user(String name) {
        User user = User.builder().name(name).email(name + "@example.invalid").password("test")
                .githubId(name).studentId(name).department("CS").academicStatus(AcademicStatus.ENROLLED).build();
        em.persist(user);
        return user;
    }
    private JudgeSubmission submission(User owner, LocalDateTime createdAt, boolean customRun) {
        var row = new JudgeSubmission(owner, em.getReference(JudgeProblem.class, problem.getId()), "python", "# source\n".repeat(450), createdAt);
        if (customRun) { row.prepareRun("input"); row.finishRun("OK", "", "한글\u0000\n\t"); }
        else { row.prepare(problem.getTestsJson(), 16); row.finish("ACCEPTED", ""); }
        em.persist(row);
        return row;
    }
    private void resetMeasurements() {
        em.flush();
        em.clear();
        statistics = em.getEntityManagerFactory().unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
        SqlCapture.clear();
    }
    private static int bytes(String value) { return value.getBytes(StandardCharsets.UTF_8).length; }
}
