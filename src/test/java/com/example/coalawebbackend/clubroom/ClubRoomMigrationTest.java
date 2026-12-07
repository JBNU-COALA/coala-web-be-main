package com.example.coalawebbackend.clubroom;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class ClubRoomMigrationTest {
    @Test void migrationCreatesTablesSeedsDefaultRoomAndRejectsInvalidRows() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:club-room-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("insert into users values(1)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261207_1200__create_club_room_reservations.sql")).populate(connection);
            try (var rows = sql.executeQuery("select id, capacity, open_time, close_time, version from club_rooms")) {
                assertThat(rows.next()).isTrue();
                assertThat(rows.getInt("capacity")).isEqualTo(10);
                assertThat(rows.getString("open_time")).startsWith("09:00");
                assertThat(rows.getLong("version")).isZero();
                assertThat(rows.next()).isFalse();
            }
            String insert = "insert into club_room_reservations(room_id,user_id,start_at,end_at,headcount,purpose,status,created_at) values";
            sql.execute(insert + "(1,1,TIMESTAMP WITH TIME ZONE '2026-12-08 13:00:00+09:00',TIMESTAMP WITH TIME ZONE '2026-12-08 14:00:00+09:00',2,'스터디','CONFIRMED',CURRENT_TIMESTAMP)");
            assertThatThrownBy(() -> sql.execute(insert + "(1,1,TIMESTAMP WITH TIME ZONE '2026-12-08 14:00:00+09:00',TIMESTAMP WITH TIME ZONE '2026-12-08 13:00:00+09:00',2,'x','CONFIRMED',CURRENT_TIMESTAMP)")).isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("update club_room_reservations set status='PENDING'")).isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("update club_room_reservations set user_id=999")).isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("update club_rooms set close_time=TIME '08:00'")).isInstanceOf(SQLException.class);
        }
    }
}
