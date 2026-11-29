package com.example.coalawebbackend.api.chat;

import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ChatMessageRepository extends JpaRepository<ChatMessage, Long> {
    Optional<ChatMessage> findByRoomIdAndSenderIdAndClientMessageId(String roomId, Long senderId, String clientMessageId);
    List<ChatMessage> findByRoomIdAndSequenceGreaterThanAndSequenceLessThanOrderBySequenceDesc(
            String roomId, long lower, long upper, Pageable pageable);
    List<ChatMessage> findByRoomIdAndSequenceGreaterThanOrderBySequenceAsc(String roomId, long after, Pageable pageable);
    Optional<ChatMessage> findFirstByRoomIdAndSequenceGreaterThanOrderBySequenceDesc(String roomId, long joinedSequence);
    long countByRoomIdAndSequenceGreaterThanAndSenderIdNot(String roomId, long sequence, Long userId);
}
