package com.example.coalawebbackend.domain.archive.repository;

import com.example.coalawebbackend.domain.archive.entity.ArchiveItem;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ArchiveItemRepository extends JpaRepository<ArchiveItem, Long> {
    java.util.Optional<ArchiveItem> findByPaperId(Long paperId);

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @org.springframework.data.jpa.repository.Query("select a from ArchiveItem a where a.id = :id")
    java.util.Optional<ArchiveItem> findForUpdate(@org.springframework.data.repository.query.Param("id") Long id);


    // Publication chronology must not depend on when a crawler inserted a record.
    // Unknown dates remain last; IDs only break ties after meaningful metadata.
    @Query(value = """
            SELECT * FROM archive_items
            WHERE removed = false AND (CAST(:category AS VARCHAR) IS NULL OR category = :category)
            ORDER BY
                CASE WHEN category = 'LABS'
                    THEN COALESCE(publication_year, EXTRACT(YEAR FROM event_date)) END DESC NULLS LAST,
                CASE WHEN category = 'LABS' THEN event_date END DESC NULLS LAST,
                CASE WHEN category = 'LABS' THEN LOWER(lab_name) END ASC NULLS LAST,
                CASE WHEN category = 'LABS' THEN LOWER(title) END ASC NULLS LAST,
                created_at DESC, archive_item_id DESC
            """, nativeQuery = true)
    List<ArchiveItem> findVisible(@Param("category") String category);
}
