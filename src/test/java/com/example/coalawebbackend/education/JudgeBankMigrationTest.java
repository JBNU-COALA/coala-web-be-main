package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.assertThat;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.charset.StandardCharsets;
import java.sql.DriverManager;
import java.util.HashSet;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class JudgeBankMigrationTest {
    @Test void expandsTheExistingCurriculumTo1020WithoutChangingItsPreviousRows() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:judge-bank;MODE=PostgreSQL", "sa", "");
                var sql = connection.createStatement()) {
            sql.execute("create table users(user_id bigint primary key)");
            var prefix = "db/migration/";
            var existing = new ResourceDatabasePopulator(
                    new ClassPathResource(prefix + "V20261129_1400__online_judge.sql"),
                    new ClassPathResource(prefix + "V20261201_1300__judge_curriculum.sql"),
                    new ClassPathResource(prefix + "V20261201_1310__judge_concepts.sql"),
                    new ClassPathResource(prefix + "V20261201_1320__complete_judge_curriculum.sql"));
            existing.setSqlScriptEncoding(StandardCharsets.UTF_8.name());
            existing.populate(connection);
            sql.execute("create table original_problems as select * from judge_problems");
            sql.execute("insert into users values (1)");
            sql.execute("insert into judge_submissions values ('bank-fixture', 1, 'coala-tool-cabinet', 'python', 'pass', 'ACCEPTED', '', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)");
            var expansion = new ResourceDatabasePopulator(
                    new ClassPathResource(prefix + "V20261201_1330__expand_judge_problem_bank.sql"));
            expansion.setSqlScriptEncoding(StandardCharsets.UTF_8.name());
            expansion.populate(connection);

            try (var tracks = sql.executeQuery("""
                    select track_id, count(*), count(distinct learning_level)
                    from judge_problems where published group by track_id
                    """)) {
                int count = 0;
                while (tracks.next()) {
                    assertThat(tracks.getInt(2)).isEqualTo(85);
                    assertThat(tracks.getInt(3)).isEqualTo(15);
                    count++;
                }
                assertThat(count).isEqualTo(12);
            }
            try (var levels = sql.executeQuery("""
                    select count(*) from judge_problems group by track_id, learning_level
                    """)) {
                int count = 0;
                while (levels.next()) {
                    assertThat(levels.getInt(1)).isBetween(5, 6);
                    count++;
                }
                assertThat(count).isEqualTo(180);
            }
            try (var original = sql.executeQuery("""
                    select count(*) from original_problems o join judge_problems p on p.id = o.id
                    where p.title = o.title and p.statement = o.statement and p.samples_json = o.samples_json
                    and p.tests_json = o.tests_json and p.track_id = o.track_id and p.learning_level = o.learning_level
                    and p.published = o.published and p.version = o.version
                    """)) {
                assertThat(original.next()).isTrue();
                assertThat(original.getInt(1)).isEqualTo(180);
            }
            try (var accepted = sql.executeQuery("select verdict from judge_submissions where id = 'bank-fixture'")) {
                assertThat(accepted.next()).isTrue();
                assertThat(accepted.getString(1)).isEqualTo("ACCEPTED");
            }
            var json = new ObjectMapper();
            try (var problems = sql.executeQuery("""
                    select p.id, p.samples_json, p.tests_json from judge_problems p
                    where not exists (select 1 from original_problems b where b.id = p.id)
                    and exists (select 1 from judge_problem_concepts c where c.problem_id = p.id)
                    """)) {
                int count = 0;
                while (problems.next()) {
                    var samples = json.readTree(problems.getString(2)).get("samples");
                    var tests = json.readTree(problems.getString(3)).get("tests");
                    assertThat(samples.size()).isBetween(1, 5);
                    assertThat(tests.size()).isBetween(4, 20);
                    var inputs = new HashSet<>(samples.findValuesAsText("input"));
                    for (var test : tests) {
                        assertThat(inputs.add(test.get("input").asText())).as(problems.getString(1)).isTrue();
                        for (var key : new String[] {"input", "output"}) {
                            assertThat(test.get(key).asText().getBytes(StandardCharsets.UTF_8).length).isBetween(1, 32768);
                        }
                    }
                    count++;
                }
                assertThat(count).isEqualTo(840);
            }
        }
    }
}
