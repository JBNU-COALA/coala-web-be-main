package com.example.coalawebbackend.domain.attachment.service;

import com.example.coalawebbackend.api.attachment.dto.AttachmentDownloadResponse;
import com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse;
import com.example.coalawebbackend.api.feedback.SiteFeedbackRepository;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.attachment.entity.Attachment;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentStatus;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentTargetType;
import com.example.coalawebbackend.domain.attachment.entity.FileCategory;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.memberservice.repository.MemberServiceRepository;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.post.entity.PostStatus;
import com.example.coalawebbackend.domain.post.repository.PostRepository;
import com.example.coalawebbackend.domain.site.repository.SiteBannerRepository;
import com.example.coalawebbackend.domain.study.StudyRecordRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.FileStorage;
import com.example.coalawebbackend.infra.storage.StoredFile;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

@Service
@lombok.extern.slf4j.Slf4j
@RequiredArgsConstructor
public class AttachmentService {

    private final AttachmentRepository attachmentRepository;
    private final PostRepository postRepository;
    private final CommentRepository commentRepository;
    private final InfoArticleRepository infoArticleRepository;
    private final MemberServiceRepository memberServiceRepository;
    private final UserRepository userRepository;
    private final FileStorage fileStorage;
    private final com.example.coalawebbackend.infra.storage.ChatImageValidator chatImageValidator;
    private final jakarta.persistence.EntityManager entityManager;
    private final StudyRecordRepository studyRecords;
    private final SiteBannerRepository siteBanners;
    private final SiteFeedbackRepository feedback;
    private final com.example.coalawebbackend.api.chat.ChatMemberRepository chatMembers;
    private final com.example.coalawebbackend.api.chat.ChatMessageRepository chatMessages;
    private final com.example.coalawebbackend.api.chat.ChatRoomRepository chatRooms;
    private final com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService sanctions;

    @Transactional
    public AttachmentUploadResponse uploadImage(User uploader, MultipartFile file) {
        return upload(uploader, file, FileCategory.IMAGE);
    }

    @Transactional
    public AttachmentUploadResponse uploadFile(User uploader, MultipartFile file) {
        return upload(uploader, file, FileCategory.ATTACHMENT);
    }

    @Transactional(readOnly = true)
    public AttachmentDownloadResponse getDownload(Long attachmentId) {
        return getDownload(attachmentId, null);
    }

    @Transactional(readOnly = true)
    public AttachmentDownloadResponse getDownload(Long attachmentId, User actor) {
        Attachment attachment = getAttachment(attachmentId);
        if (attachment.getTargetType() == AttachmentTargetType.CHAT_IMAGE) {
            validateChatDownload(attachment, actor);
        } else if (attachment.getTargetType() == AttachmentTargetType.SITE_FEEDBACK) {
            if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
            if (attachment.isTemp()) {
                if (!attachment.isUploadedBy(actor)) throw new CustomException(ErrorCode.ACCESS_DENIED);
            } else if (attachment.isActive() && attachment.getTargetId() != null) {
                var row = feedback.findById(attachment.getTargetId()).orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
                if (!row.readableBy(actor)) throw new CustomException(ErrorCode.ACCESS_DENIED);
            } else throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        } else if (attachment.getTargetType() == AttachmentTargetType.STUDY_RECORD) {
            if (!attachment.isTemp() && !attachment.isActive()) throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
            if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
            if (attachment.isTemp() && !attachment.isUploadedBy(actor)) throw new CustomException(ErrorCode.ACCESS_DENIED);
            if (attachment.isActive() && (attachment.getStudyRecordId() == null || !studyRecords.existsById(attachment.getStudyRecordId())))
                throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        } else {
            validateDownloadable(attachment);
        }
        if (!fileStorage.exists(attachment.getStoragePath())) {
            throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        }
        return new AttachmentDownloadResponse(
                fileStorage.load(attachment.getStoragePath()),
                attachment.getOriginalName(),
                attachment.getContentType(),
                attachment.getFileSize()
        );
    }

    private void validateChatDownload(Attachment file, User actor) {
        if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
        if (file.isTemp()) {
            if (!file.isUploadedBy(actor)) throw new CustomException(ErrorCode.ACCESS_DENIED);
            return;
        }
        if (!file.isActive() || file.getChatRoomId() == null) throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        var member = chatMembers.findByRoomIdAndUserId(file.getChatRoomId(), actor.getId())
                .orElseThrow(() -> new CustomException(ErrorCode.ACCESS_DENIED));
        if (file.getTargetId() != null) {
            var message = chatMessages.findById(file.getTargetId()).orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
            if (!message.getRoomId().equals(file.getChatRoomId()) || message.getSequence() <= member.getJoinedSequence())
                throw new CustomException(ErrorCode.ACCESS_DENIED);
        } else {
            var room = chatRooms.findById(file.getChatRoomId()).orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
            if (room.getImage() == null || !room.getImage().getId().equals(file.getId()))
                throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        }
    }

    @Transactional
    public AttachmentUploadResponse uploadChatImage(User actor, MultipartFile file) {
        if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
        sanctions.assertCanWriteComment(actor);
        chatImageValidator.validate(file);
        var stored = fileStorage.storeChatImage(file);
        org.springframework.transaction.support.TransactionSynchronizationManager.registerSynchronization(
                new org.springframework.transaction.support.TransactionSynchronization() {
                    @Override public void afterCompletion(int status) {
                        if (status != STATUS_COMMITTED) {
                            try { fileStorage.delete(stored.storagePath()); }
                            catch (RuntimeException error) { log.warn("Cannot clean up rolled-back chat image upload"); }
                        }
                    }
                });
        var attachment = saveUpload(actor, stored, FileCategory.IMAGE);
        attachment.reserveForChat();
        return AttachmentUploadResponse.from(attachment);
    }

    /** Caller holds the room lock. Sorted attachment locks prevent cross-room concurrent reuse. */
    @Transactional
    public List<Attachment> bindChatImages(User actor, String roomId, Long messageId, List<Long> ids) {
        if (ids == null || ids.isEmpty()) return List.of();
        if (ids.size() > 5 || ids.stream().anyMatch(id -> id == null || id <= 0)
                || new LinkedHashSet<>(ids).size() != ids.size()) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        Map<Long, Attachment> files = new java.util.HashMap<>();
        for (Long id : ids.stream().sorted().toList()) {
            var file = attachmentRepository.findForUpdate(id).orElseThrow(() -> new CustomException(ErrorCode.INVALID_ATTACHMENT));
            if (!file.isTemp() || !file.isUploadedBy(actor) || file.getTargetType() != AttachmentTargetType.CHAT_IMAGE
                    || file.getFileCategory() != FileCategory.IMAGE) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
            files.put(id, file);
        }
        for (int i = 0; i < ids.size(); i++) files.get(ids.get(i)).activateForChat(roomId, messageId, i);
        return ids.stream().map(files::get).toList();
    }

    @Transactional
    public AttachmentUploadResponse uploadStudyPhoto(User actor, MultipartFile file) {
        if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
        AttachmentUploadResponse uploaded = upload(actor, file, FileCategory.IMAGE);
        Attachment attachment = getAttachment(uploaded.attachmentId());
        attachment.reserveForStudy();
        return AttachmentUploadResponse.from(attachment);
    }

    @Transactional(readOnly = true)
    public List<Attachment> studyPhotos(String recordId) {
        return attachmentRepository.findByStudyRecordIdAndStatusOrderByDisplayOrderAsc(recordId, AttachmentStatus.ACTIVE);
    }

    private static final int STUDY_PHOTO_BATCH = 1000;

    /** Active photos of several records, grouped by record id in display order. */
    public Map<String, List<Attachment>> studyPhotos(java.util.Collection<String> recordIds) {
        if (recordIds.isEmpty()) return Map.of();
        // Chunked so a very large record list never exceeds the driver's bind-parameter limit.
        List<String> ids = List.copyOf(recordIds);
        Map<String, List<Attachment>> photos = new java.util.HashMap<>();
        for (int from = 0; from < ids.size(); from += STUDY_PHOTO_BATCH) {
            List<String> batch = ids.subList(from, Math.min(from + STUDY_PHOTO_BATCH, ids.size()));
            attachmentRepository.findByStudyRecordIdInAndStatusOrderByDisplayOrderAsc(batch, AttachmentStatus.ACTIVE)
                    .forEach(photo -> photos.computeIfAbsent(photo.getStudyRecordId(), id -> new java.util.ArrayList<>()).add(photo));
        }
        return photos;
    }

    @Transactional
    public void syncStudyPhotos(User actor, String recordId, List<Long> ids) {
        if (ids == null) return; // Older clients must not erase existing photos.
        if (ids.size() > 5 || normalizeIds(ids).size() != ids.size()) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        Map<Long, Attachment> requested = loadRequestedAttachments(ids);
        for (Long id : ids) {
            Attachment photo = requested.get(id);
            boolean existing = photo.isActive() && recordId.equals(photo.getStudyRecordId());
            boolean ownTemporary = photo.isTemp() && photo.isUploadedBy(actor);
            if (photo.getTargetType() != AttachmentTargetType.STUDY_RECORD || photo.getFileCategory() != FileCategory.IMAGE
                    || (!existing && !ownTemporary)) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        }
        studyPhotos(recordId).stream().filter(photo -> !ids.contains(photo.getId())).forEach(photo -> photo.markDeleted(actor));
        for (int index = 0; index < ids.size(); index++) requested.get(ids.get(index)).activateForStudy(recordId, index);
    }

    @Transactional
    public void deleteStudyPhotos(User actor, String recordId) {
        studyPhotos(recordId).forEach(photo -> photo.markDeleted(actor));
    }

    @Transactional
    public Long syncPostAttachments(User actor, Post post, List<Long> attachmentIds, Long thumbnailAttachmentId) {
        List<Long> normalizedIds = normalizeIds(attachmentIds);
        if (thumbnailAttachmentId != null && !normalizedIds.contains(thumbnailAttachmentId)) {
            throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        }

        List<Attachment> currentAttachments = attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                AttachmentTargetType.POST,
                post.getPostId(),
                AttachmentStatus.ACTIVE
        );
        Map<Long, Attachment> requestedAttachments = loadRequestedAttachments(normalizedIds);

        currentAttachments.stream()
                .filter(attachment -> !normalizedIds.contains(attachment.getId()))
                .forEach(attachment -> attachment.markDeleted(actor));

        for (int i = 0; i < normalizedIds.size(); i++) {
            Long attachmentId = normalizedIds.get(i);
            Attachment attachment = requestedAttachments.get(attachmentId);
            validateAttachable(actor, post, attachment);
            attachment.activate(
                    AttachmentTargetType.POST,
                    post.getPostId(),
                    i,
                    thumbnailAttachmentId != null && thumbnailAttachmentId.equals(attachmentId)
            );
        }
        return thumbnailAttachmentId;
    }

    @Transactional
    public Long syncInfoArticleAttachments(
            User actor,
            Long articleId,
            List<Long> attachmentIds,
            Long thumbnailAttachmentId
    ) {
        List<Long> normalizedIds = normalizeIds(attachmentIds);
        if (thumbnailAttachmentId != null && !normalizedIds.contains(thumbnailAttachmentId)) {
            throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        }

        List<Attachment> currentAttachments = attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                AttachmentTargetType.INFO_ARTICLE,
                articleId,
                AttachmentStatus.ACTIVE
        );
        Map<Long, Attachment> requestedAttachments = loadRequestedAttachments(normalizedIds);

        currentAttachments.stream()
                .filter(attachment -> !normalizedIds.contains(attachment.getId()))
                .forEach(attachment -> attachment.markDeleted(actor));

        for (int i = 0; i < normalizedIds.size(); i++) {
            Long attachmentId = normalizedIds.get(i);
            Attachment attachment = requestedAttachments.get(attachmentId);
            validateInfoArticleAttachable(actor, articleId, attachment);
            attachment.activate(
                    AttachmentTargetType.INFO_ARTICLE,
                    articleId,
                    i,
                    thumbnailAttachmentId != null && thumbnailAttachmentId.equals(attachmentId)
            );
        }
        return thumbnailAttachmentId;
    }

    @Transactional(readOnly = true)
    public List<Attachment> findActiveInfoArticleAttachmentsForArticles(List<Long> articleIds) {
        if (articleIds.isEmpty()) { return List.of(); }
        return attachmentRepository.findByTargetTypeAndTargetIdInAndStatus(
                AttachmentTargetType.INFO_ARTICLE, articleIds, AttachmentStatus.ACTIVE);
    }

    @Transactional(readOnly = true)
    public List<Attachment> findActiveInfoArticleAttachments(Long articleId) {
        return attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                AttachmentTargetType.INFO_ARTICLE,
                articleId,
                AttachmentStatus.ACTIVE
        );
    }

    @Transactional
    public void markInfoArticleAttachmentsDeleted(Long articleId, User actor) {
        attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                        AttachmentTargetType.INFO_ARTICLE,
                        articleId,
                        AttachmentStatus.ACTIVE
                )
                .forEach(attachment -> attachment.markDeleted(actor));
    }

    @Transactional
    public void markPostAttachmentsDeleted(Post post, User actor) {
        attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                        AttachmentTargetType.POST,
                        post.getPostId(),
                        AttachmentStatus.ACTIVE
                )
                .forEach(attachment -> attachment.markDeleted(actor));
    }

    @Transactional
    public void syncArchiveAttachment(User actor, Long archiveItemId, Long attachmentId) {
        List<Attachment> currentAttachments = attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                AttachmentTargetType.ARCHIVE,
                archiveItemId,
                AttachmentStatus.ACTIVE
        );

        if (attachmentId == null) {
            currentAttachments.forEach(attachment -> attachment.markDeleted(actor));
            return;
        }

        Attachment attachment = loadRequestedAttachments(List.of(attachmentId)).get(attachmentId);
        validateArchiveAttachable(actor, archiveItemId, attachment);

        currentAttachments.stream()
                .filter(current -> !attachmentId.equals(current.getId()))
                .forEach(current -> current.markDeleted(actor));

        attachment.activate(AttachmentTargetType.ARCHIVE, archiveItemId, 0, true);
    }

    @Transactional
    public void markArchiveAttachmentsDeleted(Long archiveItemId, User actor) {
        attachmentRepository.findByTargetTypeAndTargetIdAndStatus(
                        AttachmentTargetType.ARCHIVE,
                        archiveItemId,
                        AttachmentStatus.ACTIVE
                )
                .forEach(attachment -> attachment.markDeleted(actor));
    }

    @Transactional
    public boolean deletePhysicalFile(Attachment attachment) {
        var expected = attachment.getStatus();
        var locked = attachmentRepository.findForUpdate(attachment.getId()).orElse(null);
        if (locked == null) return false;
        entityManager.refresh(locked);
        if (locked.getStatus() != expected || locked.isActive()) return false;
        // An archive projection can share a paper's physical object.
        if (!attachmentRepository.existsByStoragePathAndStatus(locked.getStoragePath(), AttachmentStatus.ACTIVE)) {
            fileStorage.delete(locked.getStoragePath());
        }
        return true;
    }

    public List<Attachment> findCleanupTargets(AttachmentStatus status, java.time.LocalDateTime before) {
        if (status == AttachmentStatus.DELETED) {
            return attachmentRepository.findByStatusAndDeletedAtBeforeAndPurgedAtIsNull(status, before);
        }
        return attachmentRepository.findByStatusAndCreatedAtBefore(status, before);
    }

    @Transactional(readOnly = true)
    public boolean isReferencedByPublishedContent(Attachment attachment) {
        if (attachment == null || attachment.getId() == null) {
            return false;
        }
        String legacyDownloadPath = "/api/attachments/" + attachment.getId() + "/download";
        String publicDownloadPath = "/media/attachments/" + attachment.getId() + "/download";
        return postRepository.existsByContentReference(legacyDownloadPath, PostStatus.ACTIVE)
                || postRepository.existsByContentReference(publicDownloadPath, PostStatus.ACTIVE)
                || infoArticleRepository.existsByContentOrImageReference(legacyDownloadPath)
                || infoArticleRepository.existsByContentOrImageReference(publicDownloadPath)
                || memberServiceRepository.existsByImageReference(legacyDownloadPath)
                || memberServiceRepository.existsByImageReference(publicDownloadPath)
                || userRepository.existsByProfileCustomizationContaining(legacyDownloadPath)
                || userRepository.existsByProfileCustomizationContaining(publicDownloadPath)
                || siteBanners.existsByImageReference(legacyDownloadPath)
                || siteBanners.existsByImageReference(publicDownloadPath);
    }

    private AttachmentUploadResponse upload(User uploader, MultipartFile file, FileCategory category) {
        StoredFile storedFile = fileStorage.store(file, category);
        return AttachmentUploadResponse.from(saveUpload(uploader, storedFile, category));
    }

    private Attachment saveUpload(User uploader, StoredFile storedFile, FileCategory category) {
        Attachment attachment = Attachment.builder()
                .uploader(uploader)
                .fileCategory(category)
                .originalName(storedFile.originalName())
                .storedName(storedFile.storedName())
                .storagePath(storedFile.storagePath())
                .contentType(storedFile.contentType())
                .fileSize(storedFile.fileSize())
                .extension(storedFile.extension())
                .checksum(storedFile.checksum())
                .status(AttachmentStatus.TEMP)
                .build();
        return attachmentRepository.save(attachment);
    }

    private Attachment getAttachment(Long attachmentId) {
        return attachmentRepository.findById(attachmentId)
                .orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
    }

    @Transactional
    public AttachmentUploadResponse uploadFeedbackFile(User actor, MultipartFile file) {
        if (actor == null || !actor.isVerified()) throw new CustomException(ErrorCode.ACCESS_DENIED);
        var uploaded = upload(actor, file, file.getContentType() != null && file.getContentType().startsWith("image/")
                ? FileCategory.IMAGE : FileCategory.ATTACHMENT);
        var attachment = getAttachment(uploaded.attachmentId());
        attachment.reserveForFeedback();
        return AttachmentUploadResponse.from(attachment);
    }

    @Transactional
    public void attachFeedbackFiles(User actor, Long feedbackId, List<Long> ids) {
        if (ids == null) return;
        if (ids.size() > 5 || normalizeIds(ids).size() != ids.size()) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        for (Long id : ids.stream().sorted().toList()) {
            var file = attachmentRepository.findForUpdate(id).orElseThrow(() -> new CustomException(ErrorCode.INVALID_ATTACHMENT));
            if (!file.isTemp() || !file.isUploadedBy(actor) || file.getTargetType() != AttachmentTargetType.SITE_FEEDBACK)
                throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
            file.activate(AttachmentTargetType.SITE_FEEDBACK, feedbackId, ids.indexOf(id), false);
        }
    }

    @Transactional(readOnly = true)
    public List<Attachment> feedbackFiles(Long feedbackId) {
        return attachmentRepository.findByTargetTypeAndTargetIdAndStatus(AttachmentTargetType.SITE_FEEDBACK,
                feedbackId, AttachmentStatus.ACTIVE).stream().sorted(java.util.Comparator.comparingInt(Attachment::getDisplayOrder)).toList();
    }

    private void validateDownloadable(Attachment attachment) {
        if (attachment.isTemp() && attachment.getTargetType() == null && attachment.getTargetId() == null) {
            return;
        }
        if (!attachment.isActive()) {
            throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
        }
        if (attachment.getTargetType() == AttachmentTargetType.POST) {
            Post post = postRepository.findById(attachment.getTargetId())
                    .orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
            if (post.getStatus() != PostStatus.ACTIVE) {
                throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
            }
            return;
        }
        if (attachment.getTargetType() == AttachmentTargetType.COMMENT) {
            Comment comment = commentRepository.findById(attachment.getTargetId())
                    .orElseThrow(() -> new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND));
            if (!comment.isVisible() || !comment.getPost().isVisible()) {
                throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
            }
            return;
        }
        if (attachment.getTargetType() == AttachmentTargetType.USER) {
            return;
        }
        if (attachment.getTargetType() == AttachmentTargetType.INFO_ARTICLE) {
            if (!infoArticleRepository.existsById(attachment.getTargetId())) {
                throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
            }
            return;
        }
        if (attachment.getTargetType() == AttachmentTargetType.ARCHIVE) {
            return;
        }
        throw new CustomException(ErrorCode.ATTACHMENT_NOT_FOUND);
    }

    private List<Long> normalizeIds(List<Long> attachmentIds) {
        if (attachmentIds == null || attachmentIds.isEmpty()) {
            return List.of();
        }
        return new ArrayList<>(new LinkedHashSet<>(attachmentIds.stream()
                .filter(id -> id != null && id > 0)
                .toList()));
    }

    private Map<Long, Attachment> loadRequestedAttachments(List<Long> attachmentIds) {
        if (attachmentIds.isEmpty()) {
            return Map.of();
        }
        List<Attachment> attachments = attachmentRepository.findByIdIn(attachmentIds);
        if (attachments.size() != attachmentIds.size()) {
            throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        }
        return attachments.stream().collect(Collectors.toMap(Attachment::getId, Function.identity()));
    }

    private void validateAttachable(User actor, Post post, Attachment attachment) {
        if (!attachment.isUploadedBy(actor)) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
        if (attachment.isTemp() && attachment.getTargetType() == null) {
            return;
        }
        if (attachment.isActive()
                && attachment.getTargetType() == AttachmentTargetType.POST
                && post.getPostId().equals(attachment.getTargetId())) {
            return;
        }
        throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
    }

    private void validateInfoArticleAttachable(User actor, Long articleId, Attachment attachment) {
        if (attachment.isActive()
                && attachment.getTargetType() == AttachmentTargetType.INFO_ARTICLE
                && articleId.equals(attachment.getTargetId())) {
            return;
        }
        if (!attachment.isUploadedBy(actor)) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
        if (attachment.isTemp() && attachment.getTargetType() == null) {
            return;
        }
        throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
    }

    private void validateArchiveAttachable(User actor, Long archiveItemId, Attachment attachment) {
        if (attachment.isActive()
                && attachment.getTargetType() == AttachmentTargetType.ARCHIVE
                && archiveItemId.equals(attachment.getTargetId())) {
            return;
        }
        if (!attachment.isUploadedBy(actor)) {
            throw new CustomException(ErrorCode.ACCESS_DENIED);
        }
        if (attachment.isTemp() && attachment.getTargetType() == null) {
            return;
        }
        throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
    }
}
