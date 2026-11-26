package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import java.util.UUID;
import lombok.*;

@Entity @Table(name = "education_instances", uniqueConstraints = @UniqueConstraint(name = "uk_education_instance", columnNames = {"user_id", "challenge_id"}))
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationInstance {
    @Id @Column(length = 36) private String id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "user_id", nullable = false) private User user;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "challenge_id", nullable = false) private EducationChallenge challenge;
    @Column(nullable = false, columnDefinition = "text") private String detailsJson;
    @Column(nullable = false) private LocalDateTime expiresAt;
    @Column(nullable = false, length = 20) private String status;
    public EducationInstance(User user, EducationChallenge challenge) { this.id = UUID.randomUUID().toString(); this.user = user; this.challenge = challenge; }
    public void update(String details, LocalDateTime expiry) { this.detailsJson = details; this.expiresAt = expiry; this.status = "ACTIVE"; }
    public void stop() { this.status = "STOPPED"; }
}
