package com.example.coalawebbackend.domain.notification.entity;

import jakarta.persistence.*;
import lombok.*;

@Entity @Table(name = "info_interest_deliveries", uniqueConstraints = @UniqueConstraint(columnNames = {"user_id", "article_id"}))
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class InfoInterestDelivery {
    @Id @Column(length = 80) private String id;
    @Column(nullable = false) private Long userId;
    @Column(nullable = false) private Long articleId;
    @Column(nullable = false) private boolean matched;
    public InfoInterestDelivery(long userId, long articleId, boolean matched) {
        this.id = userId + ":" + articleId; this.userId = userId; this.articleId = articleId; this.matched = matched;
    }
}
