package com.example.coalawebbackend.api.feedback;

import com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class FeedbackService {
    private final SiteFeedbackRepository feedback;
    private final UserRepository users;
    private final AttachmentService attachments;
    private final SanctionPolicyService sanctions;

    private User actor(Long id) {
        var actor = users.findById(id).orElseThrow(() -> new CustomException(ErrorCode.USER_NOT_FOUND));
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        return actor;
    }

    private void highest(User user) {
        if (user.getRole() != UserRole.SUPER_ADMIN) throw new CustomException(ErrorCode.ACCESS_DENIED);
    }

    public FeedbackDtos.Page list(Long userId, boolean manage, SiteFeedback.Status status, int page) {
        User user = actor(userId);
        if (page < 0 || page > 10000) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        var pageable = PageRequest.of(page, 30);
        if (manage) highest(user);
        var rows = !manage ? feedback.findByAuthorIdOrderByCreatedAtDescIdDesc(userId, pageable)
                : status == null ? feedback.findAllByOrderByCreatedAtDescIdDesc(pageable)
                : feedback.findByStatusOrderByCreatedAtDescIdDesc(status, pageable);
        return new FeedbackDtos.Page(rows.getContent().stream().map(this::summary).toList(), rows.hasNext());
    }

    public FeedbackDtos.Detail get(Long userId, Long id) {
        User user = actor(userId);
        var row = row(id);
        if (!row.readableBy(user)) throw new CustomException(ErrorCode.ACCESS_DENIED);
        return detail(row);
    }

    @Transactional
    public FeedbackDtos.Detail create(Long userId, FeedbackDtos.Create request) {
        User user = actor(userId);
        sanctions.assertCanWriteComment(user);
        var row = feedback.save(new SiteFeedback(userId, request.category(), request.title(), request.content()));
        attachments.attachFeedbackFiles(user, row.getId(), request.attachmentIds());
        return detail(row);
    }

    @Transactional
    public AttachmentUploadResponse upload(Long userId, MultipartFile file) {
        User user = actor(userId);
        sanctions.assertCanWriteComment(user);
        return attachments.uploadFeedbackFile(user, file);
    }

    @Transactional
    public FeedbackDtos.Detail respond(Long userId, Long id, FeedbackDtos.Update request) {
        User user = actor(userId);
        highest(user);
        var row = row(id);
        if (request.version() == null || row.getVersion() != request.version())
            throw new CustomException(ErrorCode.FEEDBACK_CONFLICT);
        if ((request.status() == SiteFeedback.Status.COMPLETED || request.status() == SiteFeedback.Status.ON_HOLD)
                && (request.reply() == null || request.reply().isBlank())) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        row.respond(user, request.status(), request.reply());
        try { feedback.flush(); }
        catch (org.springframework.dao.OptimisticLockingFailureException e) { throw new CustomException(ErrorCode.FEEDBACK_CONFLICT); }
        return detail(row);
    }

    private SiteFeedback row(Long id) {
        return feedback.findById(id).orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }
    private FeedbackDtos.Summary summary(SiteFeedback row) {
        String name = users.findById(row.getAuthorId()).map(User::getName).orElse("탈퇴한 회원");
        return new FeedbackDtos.Summary(row.getId(), row.getAuthorId(), name, row.getCategory(), row.getTitle(),
                row.getStatus(), row.getCreatedAt(), row.getUpdatedAt());
    }
    private FeedbackDtos.Detail detail(SiteFeedback row) {
        return new FeedbackDtos.Detail(summary(row), row.getContent(), row.getReply(), row.getRespondedBy(),
                row.getRespondedAt(), row.getVersion(), attachments.feedbackFiles(row.getId()).stream()
                .map(AttachmentUploadResponse::from).toList());
    }
}
