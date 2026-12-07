package com.example.coalawebbackend.api.clubroom;

import jakarta.persistence.LockModeType;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ClubRoomRepository extends JpaRepository<ClubRoom, Long> {
    List<ClubRoom> findByActiveTrueOrderByIdAsc();

    /** Serialises every write that could overlap in this room (reservations and blocks). */
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select r from ClubRoom r where r.id = :id")
    Optional<ClubRoom> findForUpdate(@Param("id") Long id);
}
