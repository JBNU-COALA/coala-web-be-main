package com.example.coalawebbackend.domain.comment.service;

import com.example.coalawebbackend.api.comment.dto.CommentResponse;
import com.example.coalawebbackend.api.comment.dto.CreateCommentRequest;
import com.example.coalawebbackend.api.comment.dto.CreateCommentResponse;
import com.example.coalawebbackend.api.comment.dto.UpdateCommentRequest;
import com.example.coalawebbackend.api.comment.dto.UpdateCommentResponse;
import com.example.coalawebbackend.api.notification.service.NotificationService;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.anonymous.entity.AnonymousProfile;
import com.example.coalawebbackend.domain.anonymous.service.AnonymousProfileService;
import com.example.coalawebbackend.domain.board.entity.BoardType;
import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.entity.CommentStatus;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.moderation.entity.ContentHistoryAction;
import com.example.coalawebbackend.domain.moderation.service.ContentHistoryService;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.user.entity.User;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class CommentService {
    private final ContentHistoryService contentHistory;

    private final CommentRepository commentRepository;
    private final PermissionService permissionService;
    private final ContentSafetyService contentSafetyService;
    private final NotificationService notificationService;
    private final AnonymousProfileService anonymousProfileService;
    private static final List<CommentStatus> PUBLIC_COMMENT_STATUSES = List.of(
            CommentStatus.ACTIVE,
            CommentStatus.DELETED,
            CommentStatus.ADMIN_DELETED);

    @Transactional
    public CreateCommentResponse createComment(Post post, User user, CreateCommentRequest request) {
        permissionService.assertCanComment(user, post);
        contentSafetyService.validateMarkdown(request.getContent());
        Comment parent = null;
        Long parentCommentId = request.getParentCommentId();
        if (parentCommentId != null && parentCommentId > 0) {
            parent = getCommentInPost(post.getPostId(), parentCommentId);
            if (!parent.isVisible()) {
                throw new CustomException(ErrorCode.COMMENT_NOT_FOUND);
            }
        }
        Comment comment = parent == null
                ? Comment.create(post, user, request.getContent())
                : Comment.createReply(post, user, parent, request.getContent());
        Comment savedComment = commentRepository.save(comment);
        contentHistory.record(savedComment, user, ContentHistoryAction.CREATED, null);
        if (parent == null) {
            notificationService.notifyCommentCreated(post, savedComment);
        } else {
            notificationService.notifyReplyCreated(post, parent, savedComment);
        }
        boolean anonymous = isAnonymousBoard(savedComment);
        String displayName = anonymous
                ? anonymousProfileService.getDisplayName(post.getBoard(), user)
                : savedComment.getUser().displayName();
        return CreateCommentResponse.from(savedComment, displayName, anonymous);
    }

    public List<CommentResponse> getComments(Long postId) {
        return getComments(postId, null);
    }

    public List<CommentResponse> getComments(Long postId, Long currentUserId) {
        List<Comment> thread = commentRepository.findVisibleThread(postId, PUBLIC_COMMENT_STATUSES);
        if (thread.isEmpty()) {
            return List.of();
        }
        Map<Long, String> anonymousNames = anonymousNames(thread);
        Map<Long, List<CommentResponse>> replies = new HashMap<>();
        for (Comment comment : thread) {
            if (comment.getParent() != null) {
                replies.computeIfAbsent(comment.getParent().getId(), id -> new ArrayList<>())
                        .add(toCommentResponse(comment, List.of(), currentUserId, anonymousNames));
            }
        }
        return thread.stream()
                .filter(comment -> comment.getParent() == null)
                .map(comment -> toCommentResponse(
                        comment, replies.getOrDefault(comment.getId(), List.of()), currentUserId, anonymousNames))
                .toList();
    }



    public List<CommentResponse> getReplies(Long postId, Long parentCommentId, Long currentUserId) {
        List<Comment> found = commentRepository.findVisibleReplies(postId, parentCommentId, PUBLIC_COMMENT_STATUSES);
        Map<Long, String> anonymousNames = anonymousNames(found);
        return found.stream()
                .map(comment -> toCommentResponse(comment, List.of(), currentUserId, anonymousNames))
                .toList();
    }

    /** Board aliases of every author in one read; empty for regular boards. Comments share one post. */
    private Map<Long, String> anonymousNames(List<Comment> comments) {
        if (comments.isEmpty() || !isAnonymousBoard(comments.getFirst())) {
            return Map.of();
        }
        return anonymousProfileService.getDisplayNames(
                comments.getFirst().getPost().getBoard().getBoardId(),
                comments.stream().map(comment -> comment.getUser().getId()).collect(Collectors.toSet()));
    }

    private CommentResponse toCommentResponse(
            Comment comment, List<CommentResponse> replies, Long currentUserId, Map<Long, String> anonymousNames) {
        boolean anonymous = isAnonymousBoard(comment);
        boolean mine = currentUserId != null && currentUserId.equals(comment.getUser().getId());
        String displayName = anonymous
                ? anonymousNames.getOrDefault(comment.getUser().getId(), AnonymousProfile.DEFAULT_DISPLAY_NAME)
                : comment.getUser().displayName();
        return CommentResponse.from(comment, replies, displayName, anonymous, mine);
    }

    private boolean isAnonymousBoard(Comment comment) {
        return comment.getPost().getBoard().getType() == BoardType.ANONYMOUS;
    }

    @Transactional
    public UpdateCommentResponse updateComment(Long postId, Long commentId, UpdateCommentRequest request, User user) {
        Comment comment = getComment(commentId);
        validateCommentBelongsToPost(comment, postId);
        permissionService.assertCanUpdateComment(user, comment);
        contentSafetyService.validateMarkdown(request.getContent());
        contentHistory.record(comment, user, ContentHistoryAction.UPDATED, "before update");
        comment.update(request.getContent());
        return UpdateCommentResponse.of(comment);
    }

    @Transactional
    public void deleteComment(Long postId, Long commentId, User user) {
        Comment comment = getComment(commentId);
        validateCommentBelongsToPost(comment, postId);
        permissionService.assertCanUserDeleteComment(user, comment);
        contentHistory.record(comment, user, ContentHistoryAction.USER_DELETED, "user deleted");
        comment.softDelete(user, "사용자 삭제", false);
    }

    public Comment getComment(Long commentId) {
        return commentRepository.findById(commentId)
                .orElseThrow(() -> new CustomException(ErrorCode.COMMENT_NOT_FOUND));
    }

    private void validateCommentBelongsToPost(Comment comment, Long postId) {
        if (!comment.getPost().getPostId().equals(postId)) {
            throw new CustomException(ErrorCode.COMMENT_NOT_FOUND);
        }
    }

    public Comment getCommentInPost(Long postId, Long commentId) {
        Comment comment = getComment(commentId);
        if (!comment.getPost().getPostId().equals(postId)) {
            throw new CustomException(ErrorCode.COMMENT_NOT_FOUND);
        }
        return comment;
    }



}
