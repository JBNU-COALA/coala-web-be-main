package com.example.coalawebbackend.domain.education;

import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.persistence.*;
import java.time.LocalDateTime;
import lombok.*;

@Entity @Table(name = "education_progress", uniqueConstraints = @UniqueConstraint(name = "uk_education_progress", columnNames = {"user_id", "course_id", "lesson_id"}))
@Getter @NoArgsConstructor(access = AccessLevel.PROTECTED)
public class EducationProgress {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "user_id", nullable = false) private User user;
    @ManyToOne(fetch = FetchType.LAZY) @JoinColumn(name = "course_id", nullable = false) private EducationCourse course;
    @Column(nullable = false, length = 80) private String lessonId;
    private boolean completed;
    @Column(nullable = false) private LocalDateTime updatedAt;
    public EducationProgress(User user, EducationCourse course, String lesson) { this.user = user; this.course = course; this.lessonId = lesson; }
    public void update(boolean completed, LocalDateTime time) { this.completed = completed; this.updatedAt = time; }
}
