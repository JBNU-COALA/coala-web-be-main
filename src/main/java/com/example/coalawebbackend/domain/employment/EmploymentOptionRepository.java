package com.example.coalawebbackend.domain.employment;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
public interface EmploymentOptionRepository extends JpaRepository<EmploymentOption, String> {
    List<EmploymentOption> findAllByOrderBySortOrderAscIdAsc();
}
