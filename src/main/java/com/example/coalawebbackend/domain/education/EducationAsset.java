package com.example.coalawebbackend.domain.education;
import jakarta.persistence.*;
import java.util.UUID;
import lombok.Getter;

@Entity @Table(name = "education_assets", uniqueConstraints = @UniqueConstraint(name = "uk_education_asset", columnNames = {"challenge_id", "name"})) @Getter
public class EducationAsset {
    @Id @Column(length = 36) private String id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "challenge_id") private EducationChallenge challenge;
    @Column(nullable = false, length = 250) private String name;
    @Column(nullable = false, columnDefinition = "bytea") private byte[] contents;
    protected EducationAsset() {}
    public EducationAsset(EducationChallenge challenge, String name, byte[] contents) {
        this.id = UUID.randomUUID().toString(); this.challenge = challenge; this.name = name; this.contents = contents;
    }
    public void replace(byte[] contents) { this.contents = contents; }
}
