package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import java.nio.charset.StandardCharsets;
import java.sql.DriverManager;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class JudgeCopyeditMigrationTest {
    @Test void updatesOnlyReviewedProseAndKeepsCasesTaxonomyAndAdminEdits() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:judge-copyedit;MODE=PostgreSQL", "sa", "");
                var sql = connection.createStatement()) {
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("create table education_subjects(id varchar primary key, topics varchar(500), version bigint)");
            sql.execute("insert into education_subjects values ('algorithms','자료구조 · 알고리즘 · 문제 해결',0)");
            var prefix = "db/migration/";
            var baseline = new ResourceDatabasePopulator(
                new ClassPathResource(prefix + "V20261129_1400__online_judge.sql"),
                new ClassPathResource(prefix + "V20261201_1300__judge_curriculum.sql"),
                new ClassPathResource(prefix + "V20261201_1310__judge_concepts.sql"),
                new ClassPathResource(prefix + "V20261201_1320__complete_judge_curriculum.sql"),
                new ClassPathResource(prefix + "V20261201_1330__expand_judge_problem_bank.sql"));
            baseline.setSqlScriptEncoding(StandardCharsets.UTF_8.name());
            baseline.populate(connection);
            sql.execute("update judge_problems set statement = 'An intervening admin edit', version = 7 where id = 'coala-tool-cabinet'");
            sql.execute("create table before_prose as select * from judge_problems");
            sql.execute("create table before_concepts as select * from judge_problem_concepts");
            var migration = new ResourceDatabasePopulator(new ClassPathResource(prefix + "V20261201_1410__polish_judge_problem_prose.sql"));
            migration.setSqlScriptEncoding(StandardCharsets.UTF_8.name());
            migration.populate(connection);
            try (var rows = sql.executeQuery("""
                select count(*) from judge_problems p join before_prose b on p.id=b.id
                where p.samples_json=b.samples_json and p.tests_json=b.tests_json
                and p.track_id=b.track_id and p.learning_level=b.learning_level and p.published=b.published
                """)) {
                rows.next(); assertThat(rows.getInt(1)).isEqualTo(1020);
            }
            try (var rows = sql.executeQuery("select statement,version from judge_problems where id='coala-tool-cabinet'")) {
                rows.next(); assertThat(rows.getString(1)).isEqualTo("An intervening admin edit");
                assertThat(rows.getInt(2)).isEqualTo(7);
            }
            try (var rows = sql.executeQuery("select count(*) from judge_problems p join before_prose b on p.id=b.id where p.version=b.version+1")) {
                rows.next(); assertThat(rows.getInt(1)).isGreaterThan(900);
            }
            try (var rows = sql.executeQuery("""
                select count(*) from ((select * from before_concepts except select * from judge_problem_concepts)
                union all (select * from judge_problem_concepts except select * from before_concepts)) differences
                """)) { rows.next(); assertThat(rows.getInt(1)).isZero(); }
            try (var rows = sql.executeQuery("""
                select count(*) from judge_problems where title like '%·%' or statement like '%·%'
                or hint like '%·%' or explanation like '%·%' or learning_goal like '%·%'
                """)) { rows.next(); assertThat(rows.getInt(1)).isZero(); }
            // Reapplying the guarded statements is harmless even outside Flyway.
            sql.execute("create table after_prose as select id,version from judge_problems");
            migration.populate(connection);
            try (var rows = sql.executeQuery("select count(*) from judge_problems p join after_prose b on p.id=b.id where p.version<>b.version")) {
                rows.next(); assertThat(rows.getInt(1)).isZero();
            }
        }
    }
}
