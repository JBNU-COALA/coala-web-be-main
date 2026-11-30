package com.example.coalawebbackend.api.feedback;

import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import jakarta.persistence.*;
import java.time.Instant;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Entity
@Table(name = "site_feedback")
@Getter
@NoArgsConstructor(access = lombok.AccessLevel.PROTECTED)
public class SiteFeedback {
    public enum Category { BUG, INCONVENIENCE, SUGGESTION }
    public enum Status { RECEIVED, REVIEWING, IN_PROGRESS, COMPLETED, ON_HOLD }
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false, updatable = false)
    private Long authorId;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 30)
    private Category category;
    @Column(nullable = false, length = 100)
    private String title;
    @Column(nullable = false, columnDefinition = "TEXT")
    private String content;
    @Enumerated(EnumType.STRING) @Column(nullable = false, length = 30)
    private Status status;
    @Column(columnDefinition = "TEXT")
    private String reply;
    private Long respondedBy;
    private Instant respondedAt;
    @Column(nullable = false, updatable = false)
    private Instant createdAt;
    @Column(nullable = false)
    private Instant updatedAt;
    @Version
    private long version;

    public SiteFeedback(Long authorId, Category category, String title, String content) {
        this.authorId = authorId; this.category = category; this.title = title.strip(); this.content = content.strip();
        this.status = Status.RECEIVED; this.createdAt = Instant.now(); this.updatedAt = createdAt;
    }

    public boolean readableBy(User actor) {
        return actor != null && actor.isVerified()
                && (actor.getId().equals(authorId) || actor.getRole() == UserRole.SUPER_ADMIN);
    }

    public void respond(User actor, Status status, String reply) {
        this.status = status; this.reply = reply == null || reply.isBlank() ? null : reply.strip();
        this.respondedBy = actor.getId(); this.respondedAt = Instant.now(); this.updatedAt = respondedAt;
    }
}
