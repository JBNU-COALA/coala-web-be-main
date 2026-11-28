package com.example.coalawebbackend.domain.archive.repository;

import com.example.coalawebbackend.domain.archive.entity.ArchiveCategory;
import com.example.coalawebbackend.domain.archive.entity.ArchiveItem;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ArchiveItemRepository extends JpaRepository<ArchiveItem, Long> {
    java.util.Optional<ArchiveItem> findByPaperId(Long paperId);

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @org.springframework.data.jpa.repository.Query("select a from ArchiveItem a where a.id = :id")
    java.util.Optional<ArchiveItem> findForUpdate(@org.springframework.data.repository.query.Param("id") Long id);


    List<ArchiveItem> findAllByOrderByCreatedAtDescIdDesc();

    List<ArchiveItem> findByCategoryOrderByCreatedAtDescIdDesc(ArchiveCategory category);
}
