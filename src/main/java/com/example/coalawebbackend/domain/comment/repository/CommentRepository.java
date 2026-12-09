package com.example.coalawebbackend.domain.comment.repository;

import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.entity.CommentStatus;
import com.example.coalawebbackend.domain.post.repository.PostInteractionCount;
import java.util.List;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface CommentRepository extends JpaRepository<Comment, Long> {

    @EntityGraph(attributePaths = {"post", "post.board"})
    @Query("SELECT c FROM Comment c WHERE (:status IS NULL OR c.status = :status) AND (:q = '' OR c.id = :targetId OR LOWER(c.content) LIKE LOWER(CONCAT('%', :q, '%')))")
    Page<Comment> searchForAdmin(@Param("status") CommentStatus status, @Param("q") String query, @Param("targetId") Long targetId, Pageable pageable);

    List<Comment> findByPost_PostIdOrderByCreatedAtAsc(Long postId);

    @Query("""
            SELECT c
            FROM Comment c
            WHERE c.post.postId = :postId
              AND c.parent.id = :parentId
              AND c.status IN :statuses
            ORDER BY c.createdAt ASC
            """)
    List<Comment> findVisibleReplies(
            @Param("postId") Long postId,
            @Param("parentId") Long parentId,
            @Param("statuses") List<CommentStatus> statuses);

    /** Whole visible thread of a post in one read; callers split it into parents and replies. */
    @EntityGraph(attributePaths = {"user", "post", "post.board"})
    @Query("""
            SELECT c
            FROM Comment c
            WHERE c.post.postId = :postId
              AND c.status IN :statuses
            ORDER BY c.createdAt ASC, c.id ASC
            """)
    List<Comment> findVisibleThread(@Param("postId") Long postId, @Param("statuses") List<CommentStatus> statuses);

    long countByPost_PostId(Long postId);

    @Query("select c.post.postId as postId, count(c) as total from Comment c where c.post.postId in :ids group by c.post.postId")
    List<PostInteractionCount> countForPosts(@Param("ids") List<Long> ids);




}
