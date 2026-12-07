package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import java.sql.*;
import java.util.UUID;
import org.flywaydb.core.Flyway;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;

/** Requires a disposable local PostgreSQL. Never reads the application's database settings. */
@EnabledIfEnvironmentVariable(named = "COALA_TEST_POSTGRES_URL", matches = ".+")
class PostgresUpgradeRegressionTest {
    @Test void upgradesExistingDataAndCanRestartWithoutReapplyingMigrations() throws Exception {
        String adminUrl = System.getenv("COALA_TEST_POSTGRES_URL");
        assertThat(adminUrl).matches("jdbc:postgresql://(127\\.0\\.0\\.1|localhost):[0-9]+/coala_regression");
        String user = System.getenv("COALA_TEST_POSTGRES_USER");
        String password = System.getenv("COALA_TEST_POSTGRES_PASSWORD");
        String database = "coala_regression_" + UUID.randomUUID().toString().replace("-", "");
        String url = adminUrl.substring(0, adminUrl.lastIndexOf('/') + 1) + database;
        try (var admin = DriverManager.getConnection(adminUrl, user, password); var statement = admin.createStatement()) {
            statement.execute("CREATE DATABASE " + database);
            try {
                var before = Flyway.configure().dataSource(url, user, password).target("20261130.1200").load();
                assertThat(before.migrate().migrationsExecuted).isPositive();
                before.validate();
                try (var db = DriverManager.getConnection(url, user, password); var sql = db.createStatement()) {
                    sql.execute("""
                        insert into users(user_id,email,password,name,student_id,github_id,department,academic_status,role,verified)
                        values (9000001,'regression@example.invalid','synthetic','Regression','9000001','regression','CS','ENROLLED','USER',true)
                        """);
                    sql.execute("insert into boards(board_id,is_active,user_id,type,name) values (9000001,true,9000001,'NORMAL','Regression')");
                    sql.execute("insert into posts(post_id,view_count,board_id,user_id,title,status) values (9000001,0,9000001,9000001,'Regression','ACTIVE')");
                    sql.execute("insert into post_likes(post_like_id,user_id,post_id) values (9000001,9000001,9000001)");
                    sql.execute("alter table post_likes add constraint uk5l2rj28vw5oj6f7ox746grokg unique(user_id,post_id)");
                    // Upstream has no seeded Judge curriculum; preserve a synthetic published problem and queued job.
                    try (var rows = sql.executeQuery("select count(*) from judge_problems")) {
                        rows.next(); assertThat(rows.getInt(1)).isZero();
                    }
                    sql.execute("""
                        insert into judge_problems(id,title,statement,samples_json,tests_json,published,version)
                        values ('upgrade-regression','Regression','Synthetic','[]','{}',true,0)
                        """);
                    sql.execute("""
                        insert into judge_submissions(id,user_id,problem_id,language,source,verdict,diagnostic,created_at,stage,total_cases,tests_json)
                        values ('upgrade-queued',9000001,'upgrade-regression','python','print(1)','QUEUED','',CURRENT_TIMESTAMP,'QUEUED',1,'{}')
                        """);
                    sql.execute("""
                        insert into attachments(attachment_id,uploader_id,file_category,original_name,stored_name,storage_path,
                            content_type,file_size,status,created_at,deleted_at,checksum,display_order,is_representative)
                        values (9000001,9000001,'ATTACHMENT','paper.pdf','paper.pdf','regression/paper.pdf',
                            'application/pdf',12,'DELETED',CURRENT_TIMESTAMP - INTERVAL '60 days',CURRENT_TIMESTAMP,'tombstone',0,false),
                            (9000002,9000001,'ATTACHMENT','legacy.pdf','legacy.pdf','regression/legacy.pdf',
                            'application/pdf',12,'DELETED',CURRENT_TIMESTAMP - INTERVAL '60 days',NULL,'legacy',0,false)
                        """);
                }
                var after = Flyway.configure().dataSource(url, user, password).load();
                int pendingMigrations = after.info().pending().length;
                assertThat(pendingMigrations).isPositive();
                assertThat(after.migrate().migrationsExecuted).isEqualTo(pendingMigrations);
                assertThat(after.info().pending()).isEmpty();
                after.validate();
                assertThat(after.migrate().migrationsExecuted).isZero();
                // Validate every current ORM mapping against the upgraded real PostgreSQL schema.
                var entityManagerFactory = new org.springframework.orm.jpa.LocalContainerEntityManagerFactoryBean();
                entityManagerFactory.setDataSource(new org.springframework.jdbc.datasource.DriverManagerDataSource(url, user, password));
                entityManagerFactory.setPackagesToScan("com.example.coalawebbackend");
                entityManagerFactory.setJpaVendorAdapter(new org.springframework.orm.jpa.vendor.HibernateJpaVendorAdapter());
                entityManagerFactory.setJpaPropertyMap(java.util.Map.of("hibernate.hbm2ddl.auto", "validate",
                        "hibernate.physical_naming_strategy", "org.hibernate.boot.model.naming.PhysicalNamingStrategySnakeCaseImpl"));
                try {
                    entityManagerFactory.afterPropertiesSet();
                    assertThat(entityManagerFactory.getObject()).isNotNull();
                } finally {
                    entityManagerFactory.destroy();
                }
                try (var db = DriverManager.getConnection(url, user, password); var sql = db.createStatement()) {
                    try (var rows = sql.executeQuery("select count(*) from post_likes where post_like_id=9000001 and user_id=9000001 and post_id=9000001")) {
                        rows.next(); assertThat(rows.getInt(1)).isEqualTo(1);
                    }
                    try (var rows = sql.executeQuery("select conname from pg_constraint where conrelid='public.post_likes'::regclass and contype='u'")) {
                        assertThat(rows.next()).isTrue();
                        assertThat(rows.getString(1)).isEqualTo("uk_post_like_user_post");
                        assertThat(rows.next()).isFalse();
                    }
                    assertThatThrownBy(() -> sql.execute("insert into post_likes(user_id,post_id) values (9000001,9000001)"))
                            .isInstanceOf(SQLException.class).hasMessageContaining("uk_post_like_user_post");
                    try (var rows = sql.executeQuery("select count(*) from attachments where attachment_id in (9000001,9000002) and purged_at is null and deleted_at > CURRENT_TIMESTAMP - INTERVAL '1 minute'")) {
                        rows.next(); assertThat(rows.getInt(1)).isEqualTo(2);
                    }
                    try (var rows = sql.executeQuery("select checksum from attachments where attachment_id=9000001")) {
                        rows.next(); assertThat(rows.getString(1)).isEqualTo("tombstone");
                    }
                    // The old application can still read all pre-existing columns after this additive upgrade.
                    try (var rows = sql.executeQuery("select storage_path,status,deleted_at from attachments where attachment_id=9000001")) {
                        assertThat(rows.next()).isTrue(); assertThat(rows.getString(2)).isEqualTo("DELETED");
                    }
                    sql.execute("insert into education_runtime_leases values (9000001,'owner',CURRENT_TIMESTAMP + INTERVAL '10 minutes')");
                    assertThatThrownBy(() -> sql.execute("insert into education_runtime_leases values (9000001,'duplicate',CURRENT_TIMESTAMP)"))
                            .isInstanceOf(SQLException.class);
                    try (var rows = sql.executeQuery("select count(*) from judge_problems where published")) {
                        rows.next(); assertThat(rows.getInt(1)).isEqualTo(1081);
                    }
                    try (var rows = sql.executeQuery("select id, learning_order from judge_problems where id in ('coala-foundation-add', 'upgrade-regression') order by learning_order")) {
                        assertThat(rows.next()).isTrue();
                        assertThat(rows.getString("id")).isEqualTo("coala-foundation-add");
                        assertThat(rows.getInt("learning_order")).isEqualTo(1);
                        assertThat(rows.next()).isTrue();
                        assertThat(rows.getString("id")).isEqualTo("upgrade-regression");
                        assertThat(rows.getInt("learning_order")).isEqualTo(1000);
                        assertThat(rows.next()).isFalse();
                    }
                    try (var rows = sql.executeQuery("select verdict,stage,total_cases,source,execution_mode,stdin_base64,stdout_base64 from judge_submissions where id='upgrade-queued'")) {
                        assertThat(rows.next()).isTrue();
                        assertThat(rows.getString(1)).isEqualTo("QUEUED");
                        assertThat(rows.getString(2)).isEqualTo("QUEUED");
                        assertThat(rows.getInt(3)).isEqualTo(1);
                        assertThat(rows.getString(4)).isEqualTo("print(1)");
                        assertThat(rows.getString(5)).isEqualTo("SUBMIT");
                        assertThat(rows.getString(6)).isEmpty();
                        assertThat(rows.getString(7)).isEmpty();
                    }
                }
            } finally {
                statement.execute("DROP DATABASE " + database + " WITH (FORCE)");
            }
        }
    }
}
