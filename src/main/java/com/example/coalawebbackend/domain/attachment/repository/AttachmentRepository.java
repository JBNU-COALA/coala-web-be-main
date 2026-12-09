package com.example.coalawebbackend.domain.attachment.repository;

import com.example.coalawebbackend.domain.attachment.entity.Attachment;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentStatus;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentTargetType;
import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AttachmentRepository extends JpaRepository<Attachment, Long> {

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @org.springframework.data.jpa.repository.Query("select a from Attachment a where a.id = :id")
    java.util.Optional<Attachment> findForUpdate(@org.springframework.data.repository.query.Param("id") Long id);

    boolean existsByTargetTypeAndTargetIdAndChecksum(AttachmentTargetType targetType, Long targetId, String checksum);

    List<Attachment> findByStudyRecordIdAndStatusOrderByDisplayOrderAsc(String recordId, AttachmentStatus status);

    List<Attachment> findByStudyRecordIdInAndStatusOrderByDisplayOrderAsc(Collection<String> recordIds, AttachmentStatus status);

    List<Attachment> findByIdIn(Collection<Long> ids);

    List<Attachment> findByTargetTypeAndTargetIdInAndStatus(
            AttachmentTargetType targetType, Collection<Long> targetIds, AttachmentStatus status);

    List<Attachment> findByTargetTypeAndTargetIdAndStatus(
            AttachmentTargetType targetType,
            Long targetId,
            AttachmentStatus status
    );

    List<Attachment> findByStatusAndCreatedAtBefore(AttachmentStatus status, LocalDateTime createdAt);

    List<Attachment> findByStatusAndDeletedAtBeforeAndPurgedAtIsNull(AttachmentStatus status, LocalDateTime deletedAt);

    boolean existsByStoragePathAndStatus(String storagePath, AttachmentStatus status);
}
