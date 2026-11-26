package com.example.coalawebbackend.domain.education;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface EducationSubjectRepository extends JpaRepository<EducationSubject, String> {
    List<EducationSubject> findAllByOrderBySortOrderAscIdAsc();
}
