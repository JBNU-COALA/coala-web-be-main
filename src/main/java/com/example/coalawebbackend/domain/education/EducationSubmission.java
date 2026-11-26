package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import lombok.*;

@Entity @Table(name = "education_submissions") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationSubmission {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "user_id", nullable = false) private User user;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "challenge_id", nullable = false) private EducationChallenge challenge;
    private boolean correct;
    @Column(nullable = false) private LocalDateTime createdAt;
    public EducationSubmission(User user, EducationChallenge challenge, boolean correct, LocalDateTime time) {
        this.user = user; this.challenge = challenge; this.correct = correct; this.createdAt = time;
    }
}
