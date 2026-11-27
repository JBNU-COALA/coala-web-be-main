package com.example.coalawebbackend.domain.education;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationCourseRepository extends JpaRepository<EducationCourse, String> {
    List<EducationCourse> findBySubject_IdOrderBySortOrderAscIdAsc(String subjectId);
    long countBySubject_IdAndPublishedTrue(String subjectId);
    @org.springframework.data.jpa.repository.Query("select c.id from EducationCourse c") List<String> catalogIds();
}
