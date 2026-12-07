package com.example.coalawebbackend.api.clubroom;

import java.time.Instant;
import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ClubRoomReservationRepository extends JpaRepository<ClubRoomReservation, Long> {
    @Query("""
            select r from ClubRoomReservation r join fetch r.user
            where r.room.id = :roomId and r.status = :status and r.startAt < :to and r.endAt > :from
            order by r.startAt asc, r.id asc""")
    List<ClubRoomReservation> findOverlapping(@Param("roomId") Long roomId, @Param("status") ClubRoomReservation.Status status,
                                              @Param("from") Instant from, @Param("to") Instant to);

    @Query("""
            select count(r) from ClubRoomReservation r
            where r.room.id = :roomId and r.user.id = :userId and r.status = :status and r.endAt > :now""")
    long countUpcoming(@Param("roomId") Long roomId, @Param("userId") Long userId,
                       @Param("status") ClubRoomReservation.Status status, @Param("now") Instant now);

    @Query("""
            select r from ClubRoomReservation r join fetch r.room
            where r.user.id = :userId and r.endAt > :now order by r.startAt asc, r.id asc""")
    Slice<ClubRoomReservation> findUpcomingByUser(@Param("userId") Long userId, @Param("now") Instant now, Pageable pageable);

    @Query("""
            select r from ClubRoomReservation r join fetch r.room
            where r.user.id = :userId and r.endAt <= :now order by r.startAt desc, r.id desc""")
    Slice<ClubRoomReservation> findPastByUser(@Param("userId") Long userId, @Param("now") Instant now, Pageable pageable);
}
