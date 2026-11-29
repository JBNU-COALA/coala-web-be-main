package com.example.coalawebbackend.user;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class SignupConsentMigrationTest {
    @Test void migrationPreservesUnknownLegacyConsentAndCascadesAccountDeletion() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:signup-consent-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("insert into users values(1)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261129_1610__create_user_consents.sql"))
                    .populate(connection);
            try (var rows = sql.executeQuery("select count(*) from user_consents")) {
                rows.next();
                assertThat(rows.getLong(1)).isZero();
            }
            sql.execute("insert into user_consents(user_id,consent_type,document_version,accepted,recorded_at) values(1,'OPTIONAL_PRIVACY','v1',false,CURRENT_TIMESTAMP)");
            assertThatThrownBy(() -> sql.execute("insert into user_consents(user_id,consent_type,document_version,accepted,recorded_at) values(1,'TERMS_OF_SERVICE','v1',true,CURRENT_TIMESTAMP)"))
                    .isInstanceOf(SQLException.class);
            sql.execute("delete from users where user_id=1");
            try (var rows = sql.executeQuery("select count(*) from user_consents")) {
                rows.next();
                assertThat(rows.getLong(1)).isZero();
            }
        }
    }
}
