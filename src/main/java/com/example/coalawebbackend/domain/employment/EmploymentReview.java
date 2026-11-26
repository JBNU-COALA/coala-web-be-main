package com.example.coalawebbackend.domain.employment;

import com.example.coalawebbackend.common.entity.BaseEntity;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import lombok.Getter;

@Entity @Table(name = "employment_reviews") @Getter
public class EmploymentReview extends BaseEntity {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "user_id") private User user;
    @Column(nullable = false, length = 120) private String company;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "industry_id") private EmploymentOption industry;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "role_id") private EmploymentOption role;
    @Column(nullable = false, length = 20) private String outcome;
    @Column(nullable = false, length = 20) private String stage;
    @Column(nullable = false) private int recruitmentYear;
    @Column(nullable = false, length = 150) private String title;
    @Column(nullable = false, columnDefinition = "TEXT") private String content;
    @Version private Long version;
    protected EmploymentReview() {}
    public EmploymentReview(User user) { this.user = user; }
    public void update(String company, EmploymentOption industry, EmploymentOption role, String outcome, String stage, int year, String title, String content) {
        this.company = company; this.industry = industry; this.role = role; this.outcome = outcome;
        this.stage = stage; this.recruitmentYear = year; this.title = title; this.content = content;
    }
}
