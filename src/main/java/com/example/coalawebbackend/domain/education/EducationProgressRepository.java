package com.example.coalawebbackend.domain.education;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationProgressRepository extends JpaRepository<EducationProgress, Long> {
    List<EducationProgress> findByUser_IdAndCourse_Id(Long userId, String courseId);
    List<EducationProgress> findByCourse_Id(String courseId);
    Optional<EducationProgress> findByUser_IdAndCourse_IdAndLessonId(Long userId, String courseId, String lessonId);
}
