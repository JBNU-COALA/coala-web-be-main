package com.example.coalawebbackend.domain.user.entity;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "user_consents")
@Getter
@NoArgsConstructor(access = lombok.AccessLevel.PROTECTED)
public class UserConsent {
    public enum Type { TERMS_OF_SERVICE, REQUIRED_PRIVACY, OPTIONAL_PRIVACY }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, updatable = false)
    private Long userId;
    @Enumerated(EnumType.STRING)
    @Column(nullable = false, updatable = false, length = 30)
    private Type consentType;
    @Column(nullable = false, updatable = false, length = 80)
    private String documentVersion;
    @Column(nullable = false, updatable = false)
    private boolean accepted;
    @Column(nullable = false, updatable = false)
    private Instant recordedAt;
    @Column(updatable = false)
    private Instant agreedAt;

    public UserConsent(Long userId, Type type, String version, boolean accepted, Instant recordedAt) {
        this.userId = userId;
        this.consentType = type;
        this.documentVersion = version;
        this.accepted = accepted;
        this.recordedAt = recordedAt;
        this.agreedAt = accepted ? recordedAt : null;
    }
}
