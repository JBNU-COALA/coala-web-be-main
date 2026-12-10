package com.example.coalawebbackend.api.chat;

import jakarta.persistence.LockModeType;
import java.util.Optional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.repository.query.Param;

public interface ChatRoomRepository extends JpaRepository<ChatRoom, String> {
    Optional<ChatRoom> findByDirectKey(String directKey);

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select r from ChatRoom r where r.id = :id")
    Optional<ChatRoom> lock(@Param("id") String id);

    @Query("select r from ChatRoom r left join fetch r.image, ChatMember m where r.id = m.roomId and m.userId = :userId order by r.updatedAt desc, r.id")
    Slice<ChatRoom> findMine(@Param("userId") Long userId, Pageable pageable);
}
