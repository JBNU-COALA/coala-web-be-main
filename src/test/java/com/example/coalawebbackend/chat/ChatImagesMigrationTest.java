package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;

import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;

class ChatImagesMigrationTest {
    @Test void imagesAreUniquePerMessageAndExistingRoomsRemainValid() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:chat-images-migration;MODE=PostgreSQL", "sa", "")) {
            var sql = connection.createStatement();
            sql.execute("create table users(user_id bigint primary key)");
            sql.execute("insert into users values(1)");
            sql.execute("create table attachments(attachment_id bigint primary key,target_type varchar(30))");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261129_1600__create_chat.sql")).populate(connection);
            sql.execute("insert into chat_rooms(id,kind,owner_id,updated_at) values('room','GROUP',1,CURRENT_TIMESTAMP)");
            new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261203_2300__chat_images.sql")).populate(connection);
            sql.execute("insert into attachments(attachment_id,target_type,chat_room_id) values(1,'CHAT_IMAGE','room'),(2,'CHAT_IMAGE','room')");
            sql.execute("insert into chat_messages(id,room_id,sequence,sender_id,client_message_id,content,sent_at) values(1,'room',1,1,'a','',CURRENT_TIMESTAMP),(2,'room',2,1,'b','',CURRENT_TIMESTAMP)");
            sql.execute("insert into chat_message_attachments values(1,1,0)");
            assertThatThrownBy(() -> sql.execute("insert into chat_message_attachments values(2,1,0)")).isInstanceOf(SQLException.class);
            assertThatThrownBy(() -> sql.execute("insert into chat_message_attachments values(2,2,5)")).isInstanceOf(SQLException.class);
            sql.execute("update chat_rooms set image_attachment_id=2 where id='room'");
        }
    }
}
