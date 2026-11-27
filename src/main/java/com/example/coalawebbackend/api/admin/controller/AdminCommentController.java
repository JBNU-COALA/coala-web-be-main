package com.example.coalawebbackend.api.admin.controller;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.comment.entity.CommentStatus;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.service.UserService;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

@RestController @RequiredArgsConstructor @RequestMapping("/api/admin/comments")
public class AdminCommentController {
    private final CommentRepository comments;
    private final PermissionService permissions;
    private final UserService users;

    @GetMapping @Transactional(readOnly = true)
    public Object list(@AuthenticationPrincipal String actor, @RequestParam(required = false) CommentStatus status,
            @RequestParam(defaultValue = "") String q, @RequestParam(defaultValue = "0") int page) {
        permissions.assertModerator(users.findById(actor));
        if (page < 0 || page > 100000 || q.length() > 100) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        String query = q.trim();
        Long targetId = query.matches("#?[0-9]{1,18}") ? Long.valueOf(query.replace("#", "")) : null;
        var result = comments.searchForAdmin(status, query, targetId, PageRequest.of(page, 30, Sort.by(Sort.Direction.DESC, "createdAt", "id")));
        return Map.of("comments", result.getContent().stream().map(row -> Map.of(
                "id", row.getId(), "postId", row.getPost().getPostId(), "boardId", row.getPost().getBoard().getBoardId(),
                "postTitle", row.getPost().getTitle(), "content", row.getContent(), "status", row.getStatus(),
                "createdAt", row.getCreatedAt(), "reply", row.getParent() != null)).toList(),
                "totalPages", result.getTotalPages(), "totalElements", result.getTotalElements());
    }
}
