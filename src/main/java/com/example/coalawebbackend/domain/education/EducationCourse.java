package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "education_courses", uniqueConstraints = @UniqueConstraint(name = "uk_education_course_slug", columnNames = {"subject_id", "slug"}))
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationCourse extends BaseEntity {
    @Id @Column(length = 80) private String id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "subject_id", nullable = false) private EducationSubject subject;
    @Column(nullable = false, length = 60) private String slug;
    @Column(nullable = false, length = 150) private String title;
    @Column(nullable = false, length = 1000) private String description;
    @Column(nullable = false, columnDefinition = "text") private String content;
    @Column(nullable = false, length = 30) private String level;
    @Column(nullable = false, length = 20) private String kind;
    @Column(nullable = false, columnDefinition = "text") private String weeksJson;
    private int sortOrder;
    private boolean published;
    @Version private Long version;
    public EducationCourse(String id) { this.id = id; }
    public void update(EducationSubject subject, String slug, String title, String description, String content, String level, String kind, String weeksJson, int order, boolean published) {
        this.subject = subject; this.slug = slug; this.title = title; this.description = description;
        this.content = content; this.level = level; this.kind = kind; this.weeksJson = weeksJson; this.sortOrder = order; this.published = published;
    }
}
