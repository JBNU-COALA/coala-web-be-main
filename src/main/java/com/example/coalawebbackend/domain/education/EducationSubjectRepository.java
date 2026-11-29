package com.example.coalawebbackend.domain.education;

import jakarta.persistence.LockModeType;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Lock;
import org.springframework.data.jpa.repository.Query;

public interface EducationSubjectRepository extends JpaRepository<EducationSubject, String> {
    List<EducationSubject> findAllByOrderBySortOrderAscIdAsc();

    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select subject from EducationSubject subject where subject.id = 'hacking'")
    Optional<EducationSubject> lockHackingSubject();
}
