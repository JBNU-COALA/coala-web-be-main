package com.example.coalawebbackend.domain.education;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
public interface EducationAssetRepository extends JpaRepository<EducationAsset, String> {
    Optional<EducationAsset> findByChallenge_IdAndName(String challengeId, String name);
    boolean existsByChallenge_IdAndName(String challengeId, String name);
    @org.springframework.data.jpa.repository.Query("select concat(a.challenge.id, ':', a.name) from EducationAsset a") java.util.List<String> catalogKeys();
}
