package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class JudgeMigrationTest {
    @Test void migrationKeepsLegacyResultsAndCreatesTheQueueGate() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:judge-progress-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table judge_submissions(id varchar primary key, verdict varchar, created_at timestamp)");
            sql.execute("insert into judge_submissions values('a','ACCEPTED',CURRENT_TIMESTAMP),('b','RUNNING',CURRENT_TIMESTAMP)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261130_1200__judge_progress.sql")).populate(connection);
            try (var rows = sql.executeQuery("select verdict,stage,completed_cases from judge_submissions where id='a'")) {
                assertThat(rows.next()).isTrue(); assertThat(rows.getString(1)).isEqualTo("ACCEPTED");
                assertThat(rows.getString(2)).isEqualTo("FINISHED"); assertThat(rows.getInt(3)).isZero();
            }
            try (var rows = sql.executeQuery("select id from judge_queue_gate")) { assertThat(rows.next()).isTrue(); assertThat(rows.getLong(1)).isEqualTo(1L); }
        }
    }
}
