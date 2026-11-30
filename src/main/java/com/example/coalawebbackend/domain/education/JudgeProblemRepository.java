package com.example.coalawebbackend.domain.education;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface JudgeProblemRepository extends JpaRepository<JudgeProblem,String> {
    interface Summary {
        String getId();
        String getTitle();
        String getTrackId();
        Integer getLevel();
        String getGoal();
    }

    @Query("""
            select p.id as id, p.title as title, t.id as trackId, p.learningLevel as level, p.learningGoal as goal
            from JudgeProblem p left join p.track t where p.published = true
            order by t.sortOrder nulls last, t.id, p.learningLevel, p.id
            """)
    List<Summary> publishedSummaries();

    interface ConceptAssignment {
        String getProblemId();
        String getConceptId();
        String getTitle();
        JudgeConcept.Kind getKind();
    }

    @Query("""
            select p.id as problemId, c.id as conceptId, c.title as title, c.kind as kind
            from JudgeProblem p join p.concepts c where p.published = true order by c.kind, c.title, c.id
            """)
    List<ConceptAssignment> publishedConceptAssignments();
}
