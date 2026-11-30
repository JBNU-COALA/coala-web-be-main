package com.example.coalawebbackend.post;

import static org.assertj.core.api.Assertions.assertThat;

import com.example.coalawebbackend.common.view.ViewCountService;
import com.example.coalawebbackend.domain.anonymous.service.AnonymousProfileService;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.board.entity.Board;
import com.example.coalawebbackend.domain.board.service.BoardService;
import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.moderation.service.*;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.post.service.PostService;
import com.example.coalawebbackend.domain.postlike.entity.PostLike;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import jakarta.persistence.EntityManager;
import org.hibernate.SessionFactory;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@DataJpaTest(showSql = false, properties = "spring.jpa.properties.hibernate.generate_statistics=true")
@Import({PostService.class, AnonymousProfileService.class})
class PostListQueryTest {
    @Autowired EntityManager em;
    @Autowired PostService posts;
    @MockitoBean BoardService boards;
    @MockitoBean PermissionService permissions;
    @MockitoBean ContentSafetyService safety;
    @MockitoBean ContentHistoryService history;
    @MockitoBean AttachmentService attachments;
    @MockitoBean MarkdownArchiveService archive;
    @Autowired AnonymousProfileService anonymous;
    @MockitoBean ViewCountService views;

    @Test void aggregatesCountsAndPersonalLikesInFourQueriesForManyAuthors() {
        var viewer = user("viewer");
        var board = Board.builder().name("list").user(viewer).build();
        em.persist(board);
        for (int i = 0; i < 24; i++) {
            var post = Post.create("Post " + i, "Content", board, user("author" + i));
            em.persist(post);
            em.persist(Comment.create(post, viewer, "Comment"));
            if (i % 2 == 0) em.persist(PostLike.create(viewer, post));
        }
        em.flush(); em.clear();
        var statistics = em.getEntityManagerFactory().unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
        var result = posts.getPosts(board.getBoardId(), viewer.getId());
        assertThat(result).hasSize(24);
        assertThat(result).allSatisfy(row -> assertThat(row.getCommentCount()).isEqualTo(1));
        assertThat(result.stream().filter(row -> row.isLikedByMe()).count()).isEqualTo(12);
        assertThat(result.stream().mapToLong(row -> row.getLikeCount()).sum()).isEqualTo(12);
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(4);
    }

    @Autowired com.example.coalawebbackend.domain.comment.repository.CommentRepository comments;
    @Autowired com.example.coalawebbackend.domain.postlike.repository.PostLikeRepository likes;

    @org.junit.jupiter.params.ParameterizedTest
    @org.junit.jupiter.params.provider.CsvSource({"NORMAL,0,true", "NORMAL,1,true", "NORMAL,24,true", "NORMAL,100,true",
            "NORMAL,24,false", "ANONYMOUS,24,true", "ANONYMOUS,100,true", "ANONYMOUS,24,false"})
    void preservesCompleteResponsesWhileBoundingQueries(com.example.coalawebbackend.domain.board.entity.BoardType type,
            int count, boolean authenticated) throws Exception {
        var viewer = user("comparison-viewer");
        var board = Board.builder().name("comparison").type(type).user(viewer).build();
        em.persist(board);
        for (int i = 0; i < count; i++) {
            var author = i == 0 ? viewer : user("comparison-author" + i);
            var post = Post.create("Post " + i, "Body " + i, board, author);
            em.persist(post);
            org.springframework.test.util.ReflectionTestUtils.setField(post, "createdAt", java.time.LocalDateTime.of(2026, 11, 30, 0, 0).plusSeconds(i));
            em.persist(Comment.create(post, viewer, "Comment"));
            if (i % 2 == 0) em.persist(PostLike.create(viewer, post));
            if (type == com.example.coalawebbackend.domain.board.entity.BoardType.ANONYMOUS && i % 3 != 0) {
                var profile = com.example.coalawebbackend.domain.anonymous.entity.AnonymousProfile.createDefault(board, author);
                profile.updateDisplayName("Alias " + i); em.persist(profile);
            }
        }
        var otherBoard = Board.builder().name("other-board").type(com.example.coalawebbackend.domain.board.entity.BoardType.ANONYMOUS).user(viewer).build();
        em.persist(otherBoard);
        var foreignProfile = com.example.coalawebbackend.domain.anonymous.entity.AnonymousProfile.createDefault(otherBoard, viewer);
        foreignProfile.updateDisplayName("Must not leak across boards"); em.persist(foreignProfile);
        var hidden = Post.create("Hidden", "Excluded", board, viewer); hidden.hide(); em.persist(hidden);
        em.flush(); em.clear();
        var statistics = em.getEntityManagerFactory().unwrap(SessionFactory.class).getStatistics();
        Long viewerId = authenticated ? viewer.getId() : null;
        statistics.clear();
        var before = legacyList(board.getBoardId(), viewerId);
        long beforeQueries = statistics.getPrepareStatementCount();
        em.clear(); statistics.clear();
        var after = posts.getPosts(board.getBoardId(), viewerId);
        long afterQueries = statistics.getPrepareStatementCount();
        assertThat(after).usingRecursiveComparison().isEqualTo(before);
        assertThat(after).hasSize(count);
        long expected = count == 0 ? 1 : 3 + (authenticated ? 1 : 0)
                + (type == com.example.coalawebbackend.domain.board.entity.BoardType.ANONYMOUS ? 1 : 0);
        assertThat(afterQueries).isEqualTo(expected);
        if (count >= 24) assertThat(beforeQueries).isGreaterThan(afterQueries * 10);
        if (type == com.example.coalawebbackend.domain.board.entity.BoardType.ANONYMOUS) {
            assertThat(after).allSatisfy(row -> {
                assertThat(row.getAuthorName()).doesNotContain("Must not leak");
                if (!row.isMine()) assertThat(row.getUserId()).isNull();
            });
        }
        var path = java.nio.file.Path.of("build/reports/performance/post-list-" + type + "-" + count + "-" + authenticated + ".json");
        java.nio.file.Files.createDirectories(path.getParent());
        new com.fasterxml.jackson.databind.ObjectMapper().writerWithDefaultPrettyPrinter().writeValue(path.toFile(),
                java.util.Map.of("baseline_ref", "4c6f5b5a595bf3247cf2bef6f9a64d8e5240b5d3", "baseline", "legacy list query/render algorithm",
                        "board", type.name(), "posts", count, "authenticated", authenticated,
                        "as_is_queries", beforeQueries, "to_be_queries", afterQueries, "response_equivalent", true));
    }

    /** Pre-refactor list/render path from 4c6f5b5a. Test-only reference; never a production endpoint. */
    private java.util.List<com.example.coalawebbackend.api.post.dto.PostListResponse> legacyList(Long boardId, Long viewerId) {
        return em.createQuery("select p from Post p where p.board.boardId=:board and p.status=:status order by p.createdAt desc", Post.class)
                .setParameter("board", boardId).setParameter("status", com.example.coalawebbackend.domain.post.entity.PostStatus.ACTIVE)
                .getResultList().stream().map(post -> {
                    boolean isAnonymous = post.getBoard().getType() == com.example.coalawebbackend.domain.board.entity.BoardType.ANONYMOUS;
                    boolean mine = viewerId != null && viewerId.equals(post.getUser().getId());
                    String name;
                    if (isAnonymous) {
                        name = anonymous.getDisplayName(post.getBoard(), post.getUser());
                    } else {
                        String nickname = post.getUser().getNickname();
                        name = nickname == null || nickname.isBlank() ? post.getUser().getName() : nickname;
                    }
                    return com.example.coalawebbackend.api.post.dto.PostListResponse.from(post,
                            comments.countByPost_PostId(post.getPostId()), likes.countByPost(post),
                            viewerId != null && likes.existsByUser_IdAndPost_PostId(viewerId, post.getPostId()), name, isAnonymous, mine);
                }).toList();
    }

    private User user(String name) {
        var user = User.builder().name(name).email(name + "@example.invalid").password("test")
                .githubId(name).studentId(name).department("CS").academicStatus(AcademicStatus.ENROLLED).build();
        em.persist(user);
        return user;
    }
}
