package com.example.coalawebbackend.domain.education;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationInstanceRepository extends JpaRepository<EducationInstance, String> {
    Optional<EducationInstance> findByUser_IdAndChallenge_Id(Long userId, String challengeId);
    List<EducationInstance> findByUser_IdAndStatusAndExpiresAtAfter(Long userId, String status, LocalDateTime now);
    List<EducationInstance> findByStatusAndExpiresAtAfter(String status, LocalDateTime now);
}
