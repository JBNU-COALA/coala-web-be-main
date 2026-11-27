package com.example.coalawebbackend.domain.education;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationChallengeRepository extends JpaRepository<EducationChallenge, String> {
    List<EducationChallenge> findAllByOrderByCategoryAscPointsAscIdAsc();
    long countByIdIn(java.util.Collection<String> ids);
    @org.springframework.data.jpa.repository.Query("select c.id from EducationChallenge c") List<String> catalogIds();
}
