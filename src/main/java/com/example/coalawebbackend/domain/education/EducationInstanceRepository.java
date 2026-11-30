package com.example.coalawebbackend.domain.education;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface EducationInstanceRepository extends JpaRepository<EducationInstance, String> {
    @Query("select instance.user.id from EducationInstance instance where instance.id = :id")
    Optional<Long> findOwnerIdById(String id);
    Optional<EducationInstance> findByUser_IdAndChallenge_Id(Long userId, String challengeId);
    List<EducationInstance> findByUser_IdAndStatusAndExpiresAtAfter(Long userId, String status, LocalDateTime now);
    List<EducationInstance> findByStatusAndExpiresAtAfter(String status, LocalDateTime now);
}
