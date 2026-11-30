package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class RuntimeLifecycleMigrationTest {
    @Test void retainsDeletionDatesAndCreatesOneRuntimeReservationPerUser() throws Exception {
        try (var db = DriverManager.getConnection("jdbc:h2:mem:runtime-lifecycle;MODE=PostgreSQL", "sa", "");
             var sql = db.createStatement()) {
            sql.execute("create table users (user_id bigint primary key)");
            sql.execute("insert into users values (1)");
            sql.execute("create table attachments (id bigint primary key, status varchar(30), deleted_at timestamp, storage_path varchar(500))");
            sql.execute("insert into attachments values (1, 'DELETED', '2026-01-01 00:00:00', 'a'), (2, 'DELETED', null, 'b'), (3, 'ACTIVE', null, 'c')");
            var migrations = new ResourceDatabasePopulator(
                    new ClassPathResource("db/migration/V20261201_1200__attachment_cleanup_completion.sql"),
                    new ClassPathResource("db/migration/V20261201_1210__education_runtime_leases.sql"));
            migrations.setSqlScriptEncoding("UTF-8");
            migrations.populate(db);
            try (var rows = sql.executeQuery("select deleted_at, purged_at from attachments order by id")) {
                assertThat(rows.next()).isTrue();
                assertThat(rows.getTimestamp(1).toLocalDateTime().getYear()).isEqualTo(2026);
                assertThat(rows.getTimestamp(1).toLocalDateTime().getMonthValue()).isEqualTo(1);
                assertThat(rows.getTimestamp(2)).isNull();
                assertThat(rows.next()).isTrue();
                assertThat(rows.getTimestamp(1)).isNotNull();
                assertThat(rows.next()).isTrue();
                assertThat(rows.getTimestamp(1)).isNull();
            }
            sql.execute("insert into education_runtime_leases values (1, 'first', current_timestamp)");
            assertThatThrownBy(() -> sql.execute("insert into education_runtime_leases values (1, 'second', current_timestamp)"))
                    .isInstanceOf(SQLException.class);
        }
    }
}
