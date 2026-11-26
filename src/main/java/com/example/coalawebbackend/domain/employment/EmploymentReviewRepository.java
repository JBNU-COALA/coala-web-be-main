package com.example.coalawebbackend.domain.employment;
import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.*;
public interface EmploymentReviewRepository extends JpaRepository<EmploymentReview, Long>, JpaSpecificationExecutor<EmploymentReview> {
    @Query("select distinct r.company from EmploymentReview r order by r.company")
    List<String> companies(Pageable pageable);
}
