package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.common.entity.BaseEntity;
import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "education_subjects") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationSubject extends BaseEntity {
    @Id @Column(length = 40) private String id;
    @Column(nullable = false, length = 100) private String name;
    @Column(nullable = false, length = 500) private String topics;
    private int sortOrder;
    private boolean published;
    @Version private Long version;
    public EducationSubject(String id) { this.id = id; }
    public void update(String name, String topics, int order, boolean published) {
        this.name = name; this.topics = topics; this.sortOrder = order; this.published = published;
    }
}
