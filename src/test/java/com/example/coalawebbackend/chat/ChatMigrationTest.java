package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class ChatMigrationTest {
    @Test void migrationEnforcesMembershipSequenceAndRetryUniqueness() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:chat-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("insert into users values(1),(2)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261129_1600__create_chat.sql")).populate(connection);
            sql.execute("insert into chat_rooms values ('r', 'DIRECT', null, '1:2', 1, 0, CURRENT_TIMESTAMP)");
            sql.execute("insert into chat_members(room_id,user_id) values('r',1)");
            assertThatThrownBy(() -> sql.execute("insert into chat_members(room_id,user_id) values('r',1)"))
                    .isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("insert into chat_members(room_id,user_id) values('r',999)"))
                    .isInstanceOf(SQLException.class);
            sql.execute("insert into chat_messages(room_id,sequence,sender_id,client_message_id,content,sent_at) values('r',1,1,'retry','hello',CURRENT_TIMESTAMP)");
            assertThatThrownBy(() -> sql.execute("insert into chat_messages(room_id,sequence,sender_id,client_message_id,content,sent_at) values('r',2,1,'retry','hello',CURRENT_TIMESTAMP)"))
                    .isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("insert into chat_messages(room_id,sequence,sender_id,client_message_id,content,sent_at) values('r',1,2,'other','hello',CURRENT_TIMESTAMP)"))
                    .isInstanceOf(SQLException.class);
        }
    }
}
