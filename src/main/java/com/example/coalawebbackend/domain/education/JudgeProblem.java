package com.example.coalawebbackend.domain.education;

import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "judge_problems") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class JudgeProblem {
    @Id @Column(length = 80) private String id;
    @Column(nullable = false, length = 150) private String title;
    @Column(nullable = false, columnDefinition = "text") private String statement;
    @Column(nullable = false, columnDefinition = "text") private String samplesJson;
    @Column(nullable = false, columnDefinition = "text") private String testsJson;
    @Column(nullable = false) private boolean published;
    @Version private Long version;
    public JudgeProblem(String id) { this.id = id; }
    public void update(String title, String statement, String samples, String tests, boolean published) {
        this.title = title; this.statement = statement; this.samplesJson = samples; this.testsJson = tests; this.published = published;
    }
}
