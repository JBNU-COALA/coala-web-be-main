package com.example.coalawebbackend.api.recruit.service;

import com.example.coalawebbackend.api.notification.service.NotificationService;
import com.example.coalawebbackend.api.recruit.dto.RecruitApplicationRequest;
import com.example.coalawebbackend.api.recruit.dto.RecruitApplicationResponse;
import com.example.coalawebbackend.api.recruit.dto.RecruitCommentRequest;
import com.example.coalawebbackend.api.recruit.dto.RecruitCommentResponse;
import com.example.coalawebbackend.api.recruit.dto.RecruitPostRequest;
import com.example.coalawebbackend.api.recruit.dto.RecruitPostResponse;
import com.example.coalawebbackend.api.recruit.dto.RecruitRoleResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.common.util.UserIds;
import com.example.coalawebbackend.common.view.ViewCountService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.recruit.entity.RecruitApplication;
import com.example.coalawebbackend.domain.recruit.entity.RecruitBookmark;
import com.example.coalawebbackend.domain.recruit.entity.RecruitComment;
import com.example.coalawebbackend.domain.recruit.entity.RecruitPost;
import com.example.coalawebbackend.domain.recruit.entity.RecruitRole;
import com.example.coalawebbackend.domain.recruit.repository.RecruitApplicationRepository;
import com.example.coalawebbackend.domain.recruit.repository.RecruitBookmarkRepository;
import com.example.coalawebbackend.domain.recruit.repository.RecruitCommentRepository;
import com.example.coalawebbackend.domain.recruit.repository.RecruitPostRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.servlet.http.HttpServletRequest;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class RecruitService {

    private final RecruitPostRepository recruitPostRepository;
    private final RecruitCommentRepository recruitCommentRepository;
    private final RecruitApplicationRepository recruitApplicationRepository;
    private final RecruitBookmarkRepository recruitBookmarkRepository;
    private final UserService userService;
    private final PermissionService permissionService;
    private final com.example.coalawebbackend.domain.moderation.service.SanctionPolicyService sanctions;
    private final NotificationService notificationService;
    private final com.example.coalawebbackend.domain.study.StudyGroupRepository studyGroupRepository;
    private final ViewCountService viewCountService;

    public List<RecruitPostResponse> getRecruits(String category, String status, String query, String sort) {
        List<RecruitPost> recruits = StringUtils.hasText(category) && !"all".equalsIgnoreCase(category)
                ? recruitPostRepository.findByCategoryOrderByCreatedAtDesc(category)
                : recruitPostRepository.findAllByOrderByCreatedAtDesc();
        String normalizedQuery = query == null ? "" : query.trim().toLowerCase();
        return toPostResponses(recruits.stream()
                .filter(recruit -> !StringUtils.hasText(status)
                        || "all".equalsIgnoreCase(status)
                        || recruit.getStatus().equalsIgnoreCase(status))
                .filter(recruit -> normalizedQuery.isBlank() || matches(recruit, normalizedQuery))
                .sorted((left, right) -> {
                    if ("popular".equalsIgnoreCase(sort)) {
                        return Long.compare(right.getViews() + right.getBookmarks(), left.getViews() + left.getBookmarks());
                    }
                    return 0;
                })
                .toList());
    }

    @Transactional
    public RecruitPostResponse getRecruit(String recruitId) {
        RecruitPost recruit = getRecruitEntity(recruitId);
        recruitPostRepository.increaseViews(recruit.getId());
        return toPostResponse(getRecruitEntity(recruitId));
    }

    @Transactional
    public RecruitPostResponse getRecruit(
            String recruitId,
            String currentUserId,
            HttpServletRequest request
    ) {
        RecruitPost recruit = getRecruitEntity(recruitId);
        Long viewerId = UserIds.parseOrNull(currentUserId);
        Long authorId = recruit.getAuthor() == null ? null : recruit.getAuthor().getId();
        if (viewCountService.shouldCount("recruit", recruitId, authorId, viewerId, request)) {
            recruitPostRepository.increaseViews(recruitId);
            recruit = getRecruitEntity(recruitId);
        }
        return toPostResponse(recruit);
    }

    @Transactional
    public RecruitPostResponse createRecruit(RecruitPostRequest request, String userId) {
        User user = userService.findById(userId);
        assertCanWrite(user);
        List<RecruitPostRequest.RecruitRoleRequest> roleRequests = validatedRoles(request);
        int maxMembers = roleRequests.stream().mapToInt(role -> Math.max(role.max(), 1)).sum();
        RecruitPost recruit = RecruitPost.builder()
                .id(UUID.randomUUID().toString())
                .title(request.title().trim())
                .shortDesc(request.shortDesc().trim())
                .category(request.category())
                .status(normalizeStatus(request.status(), "open"))
                .currentMembers(0)
                .maxMembers(maxMembers)
                .host(user.displayName())
                .hostInitials(user.displayName().substring(0, 1))
                .hostTone("mint")
                .hostRole("모집 작성자")
                .author(user)
                .trustScore(88.0)
                .tags(normalizeTags(request.tags()))
                .techStack(normalizeList(request.techStack()))
                .meetingType(request.meetingType())
                .expectedDuration(request.expectedDuration())
                .detailContent(request.detailContent())
                .processList(request.processList())
                .views(0)
                .bookmarks(0)
                .build();
        for (int i = 0; i < roleRequests.size(); i++) {
            RecruitPostRequest.RecruitRoleRequest role = roleRequests.get(i);
            recruit.addRole(RecruitRole.builder()
                    .label(role.label().trim())
                    .current(0)
                    .max(Math.max(role.max(), 1))
                    .sortOrder(i)
                    .build());
        }
        return toPostResponse(recruitPostRepository.save(recruit));
    }

    @Transactional
    public RecruitPostResponse updateRecruit(User actor, String recruitId, RecruitPostRequest request) {
        RecruitPost recruit = recruitPostRepository.findForUpdate(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        assertCanManageRecruit(actor, recruit);
        assertCanWrite(actor);
        String previousStatus = recruit.getStatus();
        List<RecruitPostRequest.RecruitRoleRequest> roleRequests = validatedRoles(request);
        List<RecruitApplication> accepted = recruitApplicationRepository.findByRecruitPost_IdOrderBySubmittedAtDesc(recruitId)
                .stream().filter(application -> "accepted".equals(application.getStatus())).toList();
        for (RecruitApplication application : accepted) {
            long count = accepted.stream().filter(entry -> entry.getRole().equals(application.getRole())).count();
            if (roleRequests.stream().noneMatch(role -> role.label().trim().equals(application.getRole()) && role.max() >= count)) {
                throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
            }
        }
        int maxMembers = roleRequests.stream().mapToInt(role -> Math.max(role.max(), 1)).sum();
        recruit.update(
                request.title().trim(),
                request.shortDesc().trim(),
                request.category(),
                normalizeStatus(request.status(), recruit.getStatus()),
                maxMembers,
                normalizeTags(request.tags()),
                normalizeList(request.techStack()),
                request.meetingType().trim(),
                request.expectedDuration().trim(),
                normalizeList(request.detailContent()),
                normalizeList(request.processList())
        );
        recruit.clearRoles();
        for (int i = 0; i < roleRequests.size(); i++) {
            RecruitPostRequest.RecruitRoleRequest role = roleRequests.get(i);
            recruit.addRole(RecruitRole.builder()
                    .label(role.label().trim())
                    .current((int) accepted.stream().filter(application -> application.getRole().equals(role.label().trim())).count())
                    .max(Math.max(role.max(), 1))
                    .sortOrder(i)
                    .build());
        }
        if (!"closing-soon".equalsIgnoreCase(previousStatus)
                && "closing-soon".equalsIgnoreCase(recruit.getStatus())) {
            notificationService.notifyRecruitClosingSoon(recruit);
        }
        return toPostResponse(recruit);
    }

    public List<RecruitCommentResponse> getComments(String recruitId) {
        return recruitCommentRepository.findByRecruitPost_IdOrderByCreatedAtAsc(recruitId)
                .stream()
                .map(this::toCommentResponse)
                .toList();
    }

    @Transactional
    public RecruitCommentResponse createComment(String recruitId, RecruitCommentRequest request, String userId) {
        RecruitPost recruit = getRecruitEntity(recruitId);
        User user = userService.findById(userId);
        sanctions.assertCanWriteComment(user);
        String name = user.displayName();
        RecruitComment comment = RecruitComment.builder()
                .recruitPost(recruit)
                .author(name)
                .authorInitials(name.substring(0, 1))
                .authorTone("mint")
                .content(request.content())
                .build();
        RecruitComment savedComment = recruitCommentRepository.save(comment);
        notificationService.notifyRecruitCommentCreated(recruit, user);
        return toCommentResponse(savedComment);
    }

    @Transactional
    public RecruitApplicationResponse apply(String recruitId, RecruitApplicationRequest request, String userId) {
        RecruitPost recruit = recruitPostRepository.findForUpdate(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        User user = userService.findById(userId);
        if (!user.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        if (!Set.of("open", "closing-soon").contains(recruit.getStatus())) throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
        if (recruit.getRoles().stream().noneMatch(role -> role.getLabel().equals(request.role()))) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        RecruitApplication existingApplication = recruitApplicationRepository
                .findFirstByRecruitPost_IdAndUser_IdOrderBySubmittedAtDesc(recruitId, user.getId())
                .orElse(null);
        if (existingApplication != null) {
            if ("accepted".equals(existingApplication.getStatus())) throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
            existingApplication.update(request.role(), request.body());
            existingApplication.decide("submitted");
            return toApplicationResponse(existingApplication);
        }

        RecruitApplication application = RecruitApplication.builder()
                .recruitPost(recruit)
                .user(user)
                .role(request.role())
                .body(request.body())
                .submittedAt(LocalDateTime.now())
                .status("submitted")
                .build();
        return toApplicationResponse(recruitApplicationRepository.save(application));
    }

    public List<RecruitApplicationResponse> getMyApplications(String userId) {
        User user = userService.findById(userId);
        Set<String> seenRecruitIds = new HashSet<>();
        return recruitApplicationRepository.findByUser_IdOrderBySubmittedAtDesc(user.getId())
                .stream()
                .filter(application -> seenRecruitIds.add(application.getRecruitPost().getId()))
                .map(this::toApplicationResponse)
                .toList();
    }

    public List<RecruitApplicationResponse> getRecruitApplications(User actor, String recruitId) {
        permissionService.assertCanManageRecruit(actor, getRecruitEntity(recruitId));
        return recruitApplicationRepository.findByRecruitPost_IdOrderBySubmittedAtDesc(recruitId)
                .stream()
                .map(this::toApplicationResponse)
                .toList();
    }

    @Transactional
    public RecruitPostResponse bookmark(String recruitId, String userId) {
        User user = userService.findById(userId);
        RecruitPost recruit = recruitPostRepository.findForUpdate(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        recruitBookmarkRepository.findByRecruitPost_IdAndUser_Id(recruitId, user.getId())
                .orElseGet(() -> {
                    RecruitBookmark bookmark = RecruitBookmark.builder()
                            .recruitPost(recruit)
                            .user(user)
                            .build();
                    recruit.increaseBookmarks();
                    if ("closing-soon".equalsIgnoreCase(recruit.getStatus())) {
                        notificationService.notifyRecruitClosingSoon(user, recruit);
                    }
                    return recruitBookmarkRepository.save(bookmark);
                });
        return toPostResponse(recruit);
    }

    public List<RecruitPostResponse> getMyBookmarks(String userId) {
        User user = userService.findById(userId);
        return toPostResponses(recruitBookmarkRepository.findByUser_IdOrderByCreatedAtDescIdDesc(user.getId()).stream()
                .map(RecruitBookmark::getRecruitPost).toList());
    }

    @Transactional
    public void removeBookmark(String recruitId, String userId) {
        User user = userService.findById(userId);
        recruitPostRepository.findForUpdate(recruitId).ifPresent(recruit ->
                recruitBookmarkRepository.findByRecruitPost_IdAndUser_Id(recruitId, user.getId()).ifPresent(bookmark -> {
                    recruitBookmarkRepository.delete(bookmark);
                    recruit.decreaseBookmarks();
                }));
    }

    private RecruitPost getRecruitEntity(String recruitId) {
        return recruitPostRepository.findById(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
    }

    private boolean matches(RecruitPost recruit, String query) {
        return (recruit.getTitle() + " " + recruit.getShortDesc() + " "
                + String.join(" ", recruit.getTags()) + " " + String.join(" ", recruit.getTechStack()))
                .toLowerCase()
                .contains(query);
    }

    private List<RecruitPostResponse> toPostResponses(List<RecruitPost> recruits) {
        if (recruits.isEmpty()) {
            return List.of();
        }
        Map<String, List<RecruitCommentResponse>> comments = new HashMap<>();
        recruitCommentRepository.findForRecruits(recruits.stream().map(RecruitPost::getId).toList())
                .forEach(comment -> comments.computeIfAbsent(comment.getRecruitPost().getId(), id -> new ArrayList<>())
                        .add(toCommentResponse(comment)));
        return recruits.stream()
                .map(recruit -> toPostResponse(recruit, comments.getOrDefault(recruit.getId(), List.of())))
                .toList();
    }

    private RecruitPostResponse toPostResponse(RecruitPost recruit) {
        return toPostResponse(recruit, getComments(recruit.getId()));
    }

    private RecruitPostResponse toPostResponse(RecruitPost recruit, List<RecruitCommentResponse> comments) {
        return new RecruitPostResponse(
                recruit.getId(),
                recruit.getTitle(),
                recruit.getShortDesc(),
                recruit.getCategory(),
                recruit.getStatus(),
                recruit.getCurrentMembers(),
                recruit.getMaxMembers(),
                recruit.getHost(),
                recruit.getAuthor() == null ? null : recruit.getAuthor().getId(),
                recruit.getAuthor() == null ? recruit.getHost() : recruit.getAuthor().displayName(),
                recruit.getHostInitials(),
                recruit.getHostTone(),
                recruit.getHostRole(),
                recruit.getTrustScore(),
                recruit.getTags(),
                recruit.getTechStack(),
                recruit.getRoles().stream()
                        .map(role -> new RecruitRoleResponse(role.getLabel(), role.getCurrent(), role.getMax()))
                        .toList(),
                recruit.getMeetingType(),
                recruit.getExpectedDuration(),
                recruit.getDetailContent(),
                recruit.getProcessList(),
                comments,
                recruit.getCreatedAt() == null ? "" : recruit.getCreatedAt().toString(),
                recruit.getViews(),
                recruit.getBookmarks()
        );
    }

    private RecruitCommentResponse toCommentResponse(RecruitComment comment) {
        return new RecruitCommentResponse(
                String.valueOf(comment.getId()),
                comment.getAuthor(),
                comment.getAuthorInitials(),
                comment.getAuthorTone(),
                toTimeLabel(comment.getCreatedAt()),
                comment.getContent(),
                comment.getCreatedAt() == null ? null : comment.getCreatedAt().toString()
        );
    }

    private RecruitApplicationResponse toApplicationResponse(RecruitApplication application) {
        return new RecruitApplicationResponse(
                application.getId(),
                application.getRecruitPost().getId(),
                application.getRecruitPost().getTitle(),
                application.getRole(),
                application.getBody(),
                application.getSubmittedAt().toString(),
                application.getStatus(),
                application.getUser() == null ? null : application.getUser().getId(),
                application.getUser() == null ? "탈퇴한 사용자" : application.getUser().displayName()
        );
    }

    private String toTimeLabel(LocalDateTime createdAt) {
        if (createdAt == null) {
            return "방금 전";
        }
        long minutes = Duration.between(createdAt, LocalDateTime.now()).toMinutes();
        if (minutes < 1) return "방금 전";
        if (minutes < 60) return minutes + "분 전";
        long hours = minutes / 60;
        if (hours < 24) return hours + "시간 전";
        return (hours / 24) + "일 전";
    }

    @Transactional
    public void deleteRecruit(User actor, String recruitId) {
        RecruitPost recruit = recruitPostRepository.findForUpdate(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        assertCanManageRecruit(actor, recruit);
        if (studyGroupRepository.existsByRecruit_Id(recruitId)) throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
        recruitApplicationRepository.deleteByRecruitPost_Id(recruitId);
        recruitCommentRepository.deleteByRecruitPost_Id(recruitId);
        recruitBookmarkRepository.deleteByRecruitPost_Id(recruitId);
        recruitPostRepository.delete(recruit);
    }

    private void assertCanManageRecruit(User actor, RecruitPost recruit) {
        permissionService.assertCanManageRecruit(actor, recruit);
    }

    @Transactional
    public RecruitApplicationResponse decideApplication(User actor, String recruitId, Long applicationId, String status) {
        RecruitPost recruit = recruitPostRepository.findForUpdate(recruitId)
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        assertCanManageRecruit(actor, recruit);
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        if (!Set.of("accepted", "rejected", "submitted").contains(status)) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        RecruitApplication application = recruitApplicationRepository.findById(applicationId)
                .filter(value -> value.getRecruitPost().getId().equals(recruitId))
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        List<RecruitApplication> applications = recruitApplicationRepository.findByRecruitPost_IdOrderBySubmittedAtDesc(recruitId);
        if ("accepted".equals(status) && !"accepted".equals(application.getStatus())) {
            RecruitRole role = recruit.getRoles().stream().filter(value -> value.getLabel().equals(application.getRole()))
                    .findFirst().orElseThrow(() -> new CustomException(ErrorCode.VALIDATION_FAILED));
            long current = applications.stream().filter(value -> "accepted".equals(value.getStatus()) && value.getRole().equals(role.getLabel())).count();
            if (current >= role.getMax()) throw new CustomException(ErrorCode.POST_NOT_EDITABLE);
        }
        application.decide(status);
        for (RecruitRole role : recruit.getRoles()) {
            role.updateCurrent((int) applications.stream().filter(value -> "accepted".equals(value.getStatus()) && value.getRole().equals(role.getLabel())).count());
        }
        recruit.updateCurrentMembers((int) applications.stream().filter(value -> "accepted".equals(value.getStatus())).count());
        return toApplicationResponse(application);
    }

    private List<String> normalizeTags(List<String> tags) {
        if (tags == null || tags.isEmpty()) {
            return List.of("#모집");
        }
        return tags.stream()
                .filter(StringUtils::hasText)
                .map(String::trim)
                .map(tag -> tag.startsWith("#") ? tag : "#" + tag)
                .toList();
    }

    private List<String> normalizeList(List<String> values) {
        if (values == null) {
            return List.of();
        }
        return values.stream()
                .filter(StringUtils::hasText)
                .map(String::trim)
                .toList();
    }

    private String normalizeStatus(String status, String fallback) {
        if (!StringUtils.hasText(status)) {
            return fallback;
        }
        String normalized = status.trim().toLowerCase();
        if (Set.of("open", "closing-soon", "closed").contains(normalized)) {
            return normalized;
        }
        return fallback;
    }

    private void assertCanWrite(User actor) {
        if (!actor.isVerified()) throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        sanctions.assertCanWritePost(actor);
    }

    private List<RecruitPostRequest.RecruitRoleRequest> validatedRoles(RecruitPostRequest request) {
        Set<String> labels = new HashSet<>();
        for (RecruitPostRequest.RecruitRoleRequest role : request.roles()) {
            if (!labels.add(role.label().trim())) throw new CustomException(ErrorCode.VALIDATION_FAILED);
        }
        if (request.tags() != null && request.tags().stream()
                .anyMatch(tag -> (tag.trim().startsWith("#") ? tag.trim().length() : tag.trim().length() + 1) > 50)) {
            throw new CustomException(ErrorCode.VALIDATION_FAILED);
        }
        return request.roles();
    }
}
