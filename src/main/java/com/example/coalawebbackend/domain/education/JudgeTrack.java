package com.example.coalawebbackend.domain.education;

import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "judge_tracks") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class JudgeTrack {
    @Id @Column(length = 40) private String id;
    @Column(nullable = false, length = 80) private String title;
    @Column(nullable = false, length = 300) private String description;
    @Column(nullable = false) private int sortOrder;
}
