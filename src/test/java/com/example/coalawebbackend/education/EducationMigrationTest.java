package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.sql.DriverManager;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class EducationMigrationTest {
    @Test void everyTrackHasFifteenStagesWithPrivateCasesAndIndependentConcepts() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:judge-complete;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            var migrations = new ResourceDatabasePopulator(
                    new ClassPathResource("db/migration/V20261129_1400__online_judge.sql"),
                    new ClassPathResource("db/migration/V20261201_1300__judge_curriculum.sql"));
            migrations.setSqlScriptEncoding("UTF-8");
            migrations.populate(connection);
            sql.execute("insert into users values (1)");
            sql.execute("insert into judge_submissions values ('preserved', 1, 'coala-tool-cabinet', 'python', 'pass', 'ACCEPTED', '', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)");
            var expansion = new ResourceDatabasePopulator(
                    new ClassPathResource("db/migration/V20261201_1310__judge_concepts.sql"),
                    new ClassPathResource("db/migration/V20261201_1320__complete_judge_curriculum.sql"));
            expansion.setSqlScriptEncoding("UTF-8");
            expansion.populate(connection);
            try (var rows = sql.executeQuery("""
                    select track_id, count(*), count(distinct learning_level), min(learning_level), max(learning_level)
                    from judge_problems where published group by track_id
                    """)) {
                int tracks = 0;
                while (rows.next()) {
                    assertThat(rows.getInt(2)).isEqualTo(15);
                    assertThat(rows.getInt(3)).isEqualTo(15);
                    assertThat(rows.getInt(4)).isEqualTo(1);
                    assertThat(rows.getInt(5)).isEqualTo(15);
                    tracks++;
                }
                assertThat(tracks).isEqualTo(12);
            }
            var json = new ObjectMapper();
            try (var rows = sql.executeQuery("""
                    select id, samples_json, tests_json from judge_problems p
                    where exists (select 1 from judge_problem_concepts c where c.problem_id = p.id)
                    """)) {
                int count = 0;
                while (rows.next()) {
                    var publicCases = json.readTree(rows.getString(2)).get("samples");
                    var privateCases = json.readTree(rows.getString(3)).get("tests");
                    assertThat(publicCases.size()).isBetween(1, 5);
                    assertThat(privateCases.size()).isBetween(3, 20);
                    for (var test : privateCases) {
                        assertThat(test.get("input").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8).length).isBetween(1, 32768);
                        assertThat(test.get("output").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8).length).isBetween(1, 32768);
                        assertThat(publicCases.findValuesAsText("input")).doesNotContain(test.get("input").asText());
                    }
                    count++;
                }
                assertThat(count).isEqualTo(180);
            }
            try (var result = sql.executeQuery("select count(distinct kind) from judge_concepts")) {
                assertThat(result.next()).isTrue();
                assertThat(result.getInt(1)).isEqualTo(2);
            }
            try (var result = sql.executeQuery("select verdict from judge_submissions where id = 'preserved'")) {
                assertThat(result.next()).isTrue();
                assertThat(result.getString(1)).isEqualTo("ACCEPTED");
            }
            assertThatThrownBy(() -> sql.execute("insert into judge_problem_concepts values ('coala-tool-cabinet','missing')"))
                    .isInstanceOf(java.sql.SQLException.class);
        }
    }

    @Test void addsPublishedCurriculumAndKeepsLegacyProblemsReadable() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:judge-curriculum;MODE=PostgreSQL", "sa", "")) {
            connection.createStatement().execute("create table users(user_id bigint primary key)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261129_1400__online_judge.sql")).populate(connection);
            connection.createStatement().execute("insert into judge_problems values ('legacy', 'Legacy', 'Practice', '{}', '{}', true, 0)");
            var migration = new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261201_1300__judge_curriculum.sql"));
            migration.setSqlScriptEncoding("UTF-8");
            migration.populate(connection);
            var json = new ObjectMapper();
            try (var rows = connection.createStatement().executeQuery("""
                    select p.title, p.learning_level, p.samples_json, p.tests_json
                    from judge_problems p join judge_tracks t on t.id = p.track_id where p.published
                    order by t.sort_order, p.learning_level
                    """)) {
                int count = 0;
                while (rows.next()) {
                    assertThat(rows.getInt("learning_level")).isEqualTo(1 + 5 * (count % 3));
                    if (count == 0) assertThat(rows.getString("title")).isEqualTo("공구함 접수 기록");
                    var examples = json.readTree(rows.getString("samples_json")).get("samples");
                    var tests = json.readTree(rows.getString("tests_json")).get("tests");
                    assertThat(examples.size()).isBetween(1, 5);
                    assertThat(tests.size()).isBetween(3, 20);
                    for (var test : tests) {
                        assertThat(test.get("input").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8).length).isBetween(1, 32768);
                        assertThat(test.get("output").asText().getBytes(java.nio.charset.StandardCharsets.UTF_8).length).isBetween(1, 32768);
                    }
                    count++;
                }
                assertThat(count).isEqualTo(36);
            }
            try (var legacy = connection.createStatement().executeQuery("select learning_level from judge_problems where id = 'legacy'")) {
                assertThat(legacy.next()).isTrue();
                assertThat(legacy.getObject("learning_level")).isNull();
            }
            assertThatThrownBy(() -> connection.createStatement().execute("update judge_problems set learning_level = 16 where track_id is not null"))
                    .isInstanceOf(java.sql.SQLException.class);
        }
    }

    @Test void createsDatabaseBackedSubjectsAndEnforcesUniqueSolvesAndForeignKeys() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:education-migration;MODE=PostgreSQL", "sa", "")) {
            connection.createStatement().execute("create table users(user_id bigint primary key)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261126_2000__create_education.sql")).populate(connection);
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261126_2100__create_employment_reviews.sql")).populate(connection);
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261126_2101__seed_employment_options.sql")).populate(connection);
            connection.createStatement().execute("create table admin_action_logs (action varchar(40), target_type varchar(20))");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261127_1000__education_assets_and_admin_audit.sql")).populate(connection);
            connection.createStatement().execute("insert into admin_action_logs(action,target_type) values('IMPORT_EDUCATION','EDUCATION')");
            try (var rows = connection.createStatement().executeQuery("select count(*) from employment_options")) { rows.next(); assertThat(rows.getInt(1)).isEqualTo(15); }
            try (var rows = connection.createStatement().executeQuery("select count(*) from education_subjects")) { rows.next(); assertThat(rows.getInt(1)).isEqualTo(2); }
            assertThatThrownBy(() -> connection.createStatement().execute("insert into education_solves(user_id,challenge_id,points,created_at) values(999,'missing',50,CURRENT_TIMESTAMP)"))
                    .isInstanceOf(java.sql.SQLException.class);
        }
    }
}
