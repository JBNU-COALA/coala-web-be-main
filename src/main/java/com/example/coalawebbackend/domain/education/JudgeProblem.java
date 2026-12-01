package com.example.coalawebbackend.domain.education;

import jakarta.persistence.*;
import java.util.LinkedHashSet;
import java.util.Set;
import lombok.*;

@Entity @Table(name = "judge_problems") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class JudgeProblem {
    @Id @Column(length = 80) private String id;
    @Column(nullable = false, length = 150) private String title;
    @Column(nullable = false, columnDefinition = "text") private String statement;
    @Column(nullable = false, columnDefinition = "text") private String samplesJson;
    @Column(nullable = false, columnDefinition = "text") private String testsJson;
    @Column(nullable = false) private boolean published;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "track_id") private JudgeTrack track;
    private Integer learningLevel;
    @Column(nullable = false) private int learningOrder = 1000;
    @Column(length = 250) private String learningGoal;
    @Column(columnDefinition = "text") private String hint;
    @Column(columnDefinition = "text") private String explanation;
    @ManyToMany
    @JoinTable(name = "judge_problem_concepts", joinColumns = @JoinColumn(name = "problem_id"),
            inverseJoinColumns = @JoinColumn(name = "concept_id"))
    private Set<JudgeConcept> concepts = new LinkedHashSet<>();
    @Version private Long version;
    public JudgeProblem(String id) { this.id = id; }
    public void update(String title, String statement, String samples, String tests, boolean published) {
        this.title = title; this.statement = statement; this.samplesJson = samples; this.testsJson = tests; this.published = published;
    }
    public void updateLearning(JudgeTrack track, Integer level, String goal, String hint, String explanation) {
        this.track = track;
        this.learningLevel = level;
        this.learningGoal = goal;
        this.hint = hint;
        this.explanation = explanation;
    }
    public void updateConcepts(Set<JudgeConcept> assigned) {
        concepts.clear();
        concepts.addAll(assigned);
    }
}
