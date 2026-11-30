package com.example.coalawebbackend.feedback;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class FeedbackMigrationTest {
    @Test void migrationCreatesFeedbackAndAllowsPrivateAttachmentTarget() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:feedback-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("insert into users values(1)");
            sql.execute("create table attachments(target_type varchar(30), constraint attachments_target_type_check check(target_type in ('POST')))");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261130_1000__create_site_feedback.sql")).populate(connection);
            sql.execute("insert into attachments values('SITE_FEEDBACK')");
            sql.execute("insert into site_feedback(author_id,category,title,content,status,created_at,updated_at) values(1,'BUG','title','content','RECEIVED',CURRENT_TIMESTAMP,CURRENT_TIMESTAMP)");
            assertThatThrownBy(() -> sql.execute("update site_feedback set status='UNKNOWN'")).isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("update site_feedback set author_id=999")).isInstanceOf(SQLException.class);
            try (var rows = sql.executeQuery("select version from site_feedback")) {
                assertThat(rows.next()).isTrue();
                assertThat(rows.getLong(1)).isZero();
            }
        }
    }
}
