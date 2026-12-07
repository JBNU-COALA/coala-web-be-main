package com.example.coalawebbackend.api.clubroom;

import java.time.Instant;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ClubRoomBlockRepository extends JpaRepository<ClubRoomBlock, Long> {
    @Query("""
            select b from ClubRoomBlock b
            where b.room.id = :roomId and b.startAt < :to and b.endAt > :from
            order by b.startAt asc, b.id asc""")
    List<ClubRoomBlock> findOverlapping(@Param("roomId") Long roomId, @Param("from") Instant from, @Param("to") Instant to);
}
