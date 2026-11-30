package com.example.coalawebbackend.domain.education;

import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "judge_concepts") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class JudgeConcept {
    public enum Kind { ALGORITHM, DATA_STRUCTURE }

    @Id @Column(length = 40) private String id;
    @Column(nullable = false, length = 80) private String title;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 16) private Kind kind;
}
