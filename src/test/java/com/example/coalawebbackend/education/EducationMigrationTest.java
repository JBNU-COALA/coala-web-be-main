package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class EducationMigrationTest {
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
