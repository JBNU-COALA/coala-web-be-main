package com.example.coalawebbackend.domain.education;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.*;

/** Cross-process reservation; no database transaction stays open during runtime IO. */
@Entity @Table(name = "education_runtime_leases")
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationRuntimeLease {
    @Id private Long userId;
    @Column(nullable = false, length = 36) private String token;
    @Column(nullable = false) private Instant expiresAt;

    public EducationRuntimeLease(Long userId, String token, Instant expiresAt) {
        this.userId = userId; renew(token, expiresAt);
    }

    public void renew(String token, Instant expiresAt) { this.token = token; this.expiresAt = expiresAt; }
}
