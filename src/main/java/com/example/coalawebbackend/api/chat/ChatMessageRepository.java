package com.example.coalawebbackend.api.chat;

import java.util.Collection;
import java.util.List;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ChatMessageRepository extends JpaRepository<ChatMessage, Long> {
    Optional<ChatMessage> findByRoomIdAndSenderIdAndClientMessageId(String roomId, Long senderId, String clientMessageId);
    List<ChatMessage> findByRoomIdAndSequenceGreaterThanAndSequenceLessThanOrderBySequenceDesc(
            String roomId, long lower, long upper, Pageable pageable);
    List<ChatMessage> findByRoomIdAndSequenceGreaterThanOrderBySequenceAsc(String roomId, long after, Pageable pageable);
    Optional<ChatMessage> findFirstByRoomIdAndSequenceGreaterThanOrderBySequenceDesc(String roomId, long joinedSequence);
    long countByRoomIdAndSequenceGreaterThanAndSenderIdNot(String roomId, long sequence, Long userId);

    /** Latest message each room shows to this member; messages sent before the member joined stay hidden. */
    @Query("""
            select m from ChatMessage m, ChatMember me
            where me.userId = :userId and me.roomId in :roomIds and m.roomId = me.roomId
              and m.sequence = (select max(x.sequence) from ChatMessage x
                                where x.roomId = me.roomId and x.sequence > me.joinedSequence)""")
    List<ChatMessage> findLastVisible(@Param("userId") Long userId, @Param("roomIds") Collection<String> roomIds);

    /** Rows of [roomId, unread count]; rooms without unread messages are absent. */
    @Query("""
            select m.roomId, count(m) from ChatMessage m, ChatMember me
            where me.userId = :userId and me.roomId in :roomIds and m.roomId = me.roomId
              and m.sequence > me.lastReadSequence and m.senderId <> :userId
            group by m.roomId""")
    List<Object[]> countUnread(@Param("userId") Long userId, @Param("roomIds") Collection<String> roomIds);
}
