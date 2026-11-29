package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "education_challenges") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationChallenge extends BaseEntity {
    @Id @Column(length = 80) private String id;
    @Column(nullable = false, length = 150) private String title;
    @Column(nullable = false, length = 30) private String category;
    @Column(nullable = false, length = 20) private String difficulty;
    private int points;
    @Column(nullable = false, length = 20) private String challengeType;
    @Column(nullable = false, columnDefinition = "text") private String detailsJson;
    @Column(length = 100) private String answerHash;
    @Column(length = 500) private String sourceUrl;
    @Column(length = 80) private String sourceLicense;
    private boolean published;
    @Version private Long version;
    public EducationChallenge(String id) { this.id = id; }
    public void updateProvenance(String sourceUrl, String sourceLicense) {
        this.sourceUrl = sourceUrl;
        this.sourceLicense = sourceLicense;
    }
    public void update(String title, String category, String difficulty, int points, String type, String details, String answerHash, boolean published) {
        this.title = title; this.category = category; this.difficulty = difficulty; this.points = points;
        this.challengeType = type; this.detailsJson = details; this.answerHash = answerHash; this.published = published;
    }
}
