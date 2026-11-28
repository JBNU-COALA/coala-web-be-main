package com.example.coalawebbackend.domain.knowledge.repository;

import com.example.coalawebbackend.domain.knowledge.entity.DiscoveryKnowledge;
import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface DiscoveryKnowledgeRepository extends JpaRepository<DiscoveryKnowledge, String> {
    @Query("select k from DiscoveryKnowledge k where lower(k.title) like :query escape '!' "
            + "or lower(k.content) like :query escape '!' order by k.sourceDate desc, k.sourceKey")
    List<DiscoveryKnowledge> search(@Param("query") String query, Pageable pageable);
}
