package com.example.coalawebbackend.domain.notification.entity;

import jakarta.persistence.*;
import java.time.LocalDateTime;
import lombok.*;

@Entity @Table(name = "info_interest_preferences") @Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class InfoInterestPreference {
    @Id private Long userId;
    @Column(nullable = false) private boolean enabled;
    @Column(nullable = false, columnDefinition = "TEXT") private String keywordsJson = "[]";
    @Column(nullable = false, columnDefinition = "TEXT") private String categoriesJson = "[]";
    @Column(nullable = false) private boolean includeLab;
    @Column(nullable = false) private LocalDateTime enabledAt;
    public InfoInterestPreference(Long userId, LocalDateTime now) { this.userId = userId; this.enabledAt = now; }
    public void update(boolean enabled, String keywords, String categories, boolean includeLab, LocalDateTime now) {
        if (enabled && !this.enabled) this.enabledAt = now;
        this.enabled = enabled; this.keywordsJson = keywords; this.categoriesJson = categories; this.includeLab = includeLab;
    }
}
