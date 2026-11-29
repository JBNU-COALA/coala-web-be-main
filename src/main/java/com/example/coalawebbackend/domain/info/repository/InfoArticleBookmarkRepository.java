package com.example.coalawebbackend.domain.info.repository;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoArticleBookmark;
import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface InfoArticleBookmarkRepository extends JpaRepository<InfoArticleBookmark, Long> {
    @Query("select b.article.id as articleId, count(b) as total from InfoArticleBookmark b where b.article.id in :ids group by b.article.id")
    List<ArticleInteractionCount> countForArticles(@Param("ids") List<Long> ids);

    @Query("select b.article.id from InfoArticleBookmark b where b.user.id = :userId and b.article.id in :ids")
    java.util.Set<Long> findArticleIdsForUser(@Param("userId") Long userId, @Param("ids") List<Long> ids);

    @EntityGraph(attributePaths = "article")
    List<InfoArticleBookmark> findTop12ByUser_IdOrderByCreatedAtDescIdDesc(Long userId);
    Optional<InfoArticleBookmark> findByUser_IdAndArticle_Id(Long userId, Long articleId);
    boolean existsByUser_IdAndArticle_Id(Long userId, Long articleId);
    long countByArticle_Id(Long articleId);
    @EntityGraph(attributePaths = {"article", "article.author"})
    List<InfoArticleBookmark> findByUser_IdOrderByCreatedAtDescIdDesc(Long userId);
    void deleteByArticle(InfoArticle article);
}
