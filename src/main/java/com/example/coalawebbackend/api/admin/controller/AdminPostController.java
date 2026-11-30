package com.example.coalawebbackend.api.admin.controller;

import com.example.coalawebbackend.api.admin.dto.AdminContentResponse;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.ArticleInteractionCount;
import com.example.coalawebbackend.domain.info.repository.InfoArticleBookmarkRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.infolike.repository.InfoArticleLikeRepository;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.post.entity.PostStatus;
import com.example.coalawebbackend.domain.post.repository.PostRepository;
import com.example.coalawebbackend.domain.recruit.repository.RecruitPostRepository;
import com.example.coalawebbackend.domain.user.service.UserService;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Sort;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/admin/posts")
public class AdminPostController {

    private final PostRepository postRepository;
    private final InfoArticleRepository infoArticleRepository;
    private final InfoArticleBookmarkRepository bookmarkRepository;
    private final InfoArticleLikeRepository likeRepository;
    private final RecruitPostRepository recruitPostRepository;
    private final UserService userService;
    private final PermissionService permissionService;

    @GetMapping
    @Transactional(readOnly = true)
    public ResponseEntity<List<AdminContentResponse>> getPosts(
            @AuthenticationPrincipal String adminId,
            @RequestParam(required = false) PostStatus status
    ) {
        permissionService.assertModerator(userService.findById(adminId));
        List<AdminContentResponse> contents = new ArrayList<>((status == null
                        ? postRepository.findAll(Sort.by(Sort.Direction.DESC, "createdAt"))
                        : postRepository.findByStatusOrderByCreatedAtDesc(status))
                .stream()
                .map(AdminContentResponse::fromPost)
                .toList());
        if (status == null) {
            var articles = infoArticleRepository.findAllByOrderBySourceDateDescIdDesc();
            if (!articles.isEmpty()) {
                var ids = articles.stream().map(InfoArticle::getId).toList();
                var bookmarks = bookmarkRepository.countForArticles(ids).stream().collect(Collectors.toMap(
                        ArticleInteractionCount::getArticleId, ArticleInteractionCount::getTotal));
                var likes = likeRepository.countForArticles(ids).stream().collect(Collectors.toMap(
                        ArticleInteractionCount::getArticleId, ArticleInteractionCount::getTotal));
                contents.addAll(articles.stream().map(article -> AdminContentResponse.fromInfo(article,
                        likes.getOrDefault(article.getId(), 0L), bookmarks.getOrDefault(article.getId(), 0L))).toList());
            }
            contents.addAll(recruitPostRepository.findAllByOrderByCreatedAtDesc()
                    .stream()
                    .map(AdminContentResponse::fromRecruit)
                    .toList());
        }
        contents.sort(Comparator.comparing(AdminContentResponse::createdAt, Comparator.nullsLast(Comparator.naturalOrder())).reversed());
        return ResponseEntity.ok(contents);
    }
}
