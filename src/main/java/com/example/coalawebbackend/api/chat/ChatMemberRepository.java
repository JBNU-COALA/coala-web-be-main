package com.example.coalawebbackend.api.chat;

import java.util.Collection;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ChatMemberRepository extends JpaRepository<ChatMember, Long> {
    Optional<ChatMember> findByRoomIdAndUserId(String roomId, Long userId);
    List<ChatMember> findByRoomIdOrderByUserId(String roomId);
    List<ChatMember> findByRoomIdInOrderByRoomIdAscUserIdAsc(Collection<String> roomIds);
}
