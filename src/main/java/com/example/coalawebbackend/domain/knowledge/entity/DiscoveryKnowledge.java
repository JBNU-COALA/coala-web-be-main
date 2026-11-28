package com.example.coalawebbackend.domain.knowledge.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.LocalDate;
import lombok.AccessLevel;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "discovery_knowledge")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
@AllArgsConstructor
public class DiscoveryKnowledge {
    @Id @Column(length = 64)
    private String sourceKey;
    @Column(nullable = false, length = 500)
    private String title;
    @Column(nullable = false, length = 1000)
    private String sourceUrl;
    @Column(nullable = false)
    private LocalDate sourceDate;
    @Column(nullable = false, length = 30)
    private String tag;
    @Column(nullable = false, length = 64)
    private String evidenceHash;
    @Column(nullable = false, length = 100)
    private String model;
    @Column(nullable = false, columnDefinition = "TEXT")
    private String content;
}
