package com.example.coalawebbackend.domain.education;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
public interface JudgeProblemRepository extends JpaRepository<JudgeProblem,String> {
    List<JudgeProblem> findByPublishedTrueOrderByIdAsc();
}
