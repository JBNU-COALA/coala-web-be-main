package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import lombok.*;

@Entity @Table(name = "education_solves", uniqueConstraints = @UniqueConstraint(name = "uk_education_solve", columnNames = {"user_id", "challenge_id"}))
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationSolve {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "user_id", nullable = false) private User user;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "challenge_id", nullable = false) private EducationChallenge challenge;
    private int points;
    @Column(nullable = false) private LocalDateTime createdAt;
    public EducationSolve(User user, EducationChallenge challenge, LocalDateTime time) {
        this.user = user; this.challenge = challenge; this.points = challenge.getPoints(); this.createdAt = time;
    }
}
