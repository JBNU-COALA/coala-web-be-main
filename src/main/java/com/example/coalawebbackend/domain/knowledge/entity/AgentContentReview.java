package com.example.coalawebbackend.domain.knowledge.entity;

import com.example.coalawebbackend.common.entity.BaseEntity;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;
import lombok.AccessLevel;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "agent_content_reviews")
@Getter
@NoArgsConstructor(access = AccessLevel.PROTECTED)
public class AgentContentReview extends BaseEntity {
    @Id @Column(length = 64)
    private String id;
    @Column(nullable = false, length = 30)
    private String targetType;
    @Column(nullable = false, length = 80)
    private String targetId;
    @Column(nullable = false, length = 64)
    private String sourceHash;
    @Column(nullable = false, length = 30)
    private String recommendation;
    @Column(nullable = false, length = 30)
    private String status;
    @Column(nullable = false, length = 100)
    private String model;
    @Column(nullable = false, columnDefinition = "TEXT")
    private String reviewJson;
    @Column(columnDefinition = "TEXT")
    private String receiptJson;
    @Version
    private long version;

    public AgentContentReview(String id, String targetType, String targetId, String sourceHash,
            String recommendation, String model, String reviewJson) {
        this.id = id; this.targetType = targetType; this.targetId = targetId; this.sourceHash = sourceHash;
        this.recommendation = recommendation; this.model = model; this.reviewJson = reviewJson;
        this.status = "KEEP".equals(recommendation) ? "CHECKED" : "PENDING";
    }

    public void finish(String status, String receipt) {
        this.status = status; this.receiptJson = receipt;
    }
}
