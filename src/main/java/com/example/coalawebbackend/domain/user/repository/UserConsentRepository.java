package com.example.coalawebbackend.domain.user.repository;

import com.example.coalawebbackend.domain.user.entity.UserConsent;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface UserConsentRepository extends JpaRepository<UserConsent, Long> {
    List<UserConsent> findByUserIdOrderByIdAsc(Long userId);
}
