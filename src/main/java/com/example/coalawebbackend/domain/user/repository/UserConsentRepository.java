package com.example.coalawebbackend.domain.user.repository;

import com.example.coalawebbackend.domain.user.entity.UserConsent;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface UserConsentRepository extends JpaRepository<UserConsent, Long> {
    List<UserConsent> findByUserIdOrderByIdAsc(Long userId);
    Optional<UserConsent> findFirstByUserIdAndConsentTypeOrderByIdDesc(Long userId, UserConsent.Type consentType);
}
