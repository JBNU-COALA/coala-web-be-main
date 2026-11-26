package com.example.coalawebbackend.domain.employment;

import jakarta.persistence.*;
import lombok.Getter;

@Entity @Table(name = "employment_options") @Getter
public class EmploymentOption {
    @Id @Column(length = 80) private String id;
    @Column(nullable = false, length = 20) private String kind;
    @Column(nullable = false, length = 100) private String label;
    @Column(nullable = false) private int sortOrder;
    @Column(nullable = false) private boolean published;
    @Version private Long version;
    protected EmploymentOption() {}
    public EmploymentOption(String id, String kind) { this.id = id; this.kind = kind; }
    public void update(String label, int order, boolean published) { this.label = label; this.sortOrder = order; this.published = published; }
}
