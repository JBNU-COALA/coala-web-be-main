package com.example.coalawebbackend.domain.education;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationSolveRepository extends JpaRepository<EducationSolve, Long> {
    List<EducationSolve> findByUser_Id(Long userId);
    boolean existsByUser_IdAndChallenge_Id(Long userId, String challengeId);
    long countByChallenge_Id(String challengeId);
}
