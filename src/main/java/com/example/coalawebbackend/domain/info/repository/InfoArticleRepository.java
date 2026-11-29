package com.example.coalawebbackend.domain.info.repository;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface InfoArticleRepository extends JpaRepository<InfoArticle, Long> {
    java.util.List<InfoArticle> findByTitleIgnoreCaseAndPublicationYearIsNotNull(String title);

    boolean existsByPublicationKey(String publicationKey);
    boolean existsByPublicationYearAndTitleIgnoreCaseAndMeta(Integer publicationYear, String title, String meta);

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    java.util.Optional<InfoArticle> findByPublicationKey(String publicationKey);

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    java.util.List<InfoArticle> findAllByPublicationYearAndTitleIgnoreCaseAndMeta(Integer publicationYear, String title, String meta);

    @Query("""
            select a from InfoArticle a
            where (:category is null or a.category = :category)
              and (lower(a.title) like :query escape '!'
                or lower(a.meta) like :query escape '!'
                or lower(a.content) like :query escape '!')
            order by a.sourceDate desc, a.id desc
            """)
    List<InfoArticle> searchForKora(@Param("category") InfoCategory category,
            @Param("query") String query, org.springframework.data.domain.Pageable pageable);

    @org.springframework.data.jpa.repository.Lock(jakarta.persistence.LockModeType.PESSIMISTIC_WRITE)
    @Query("select article from InfoArticle article where article.id = :id")
    java.util.Optional<InfoArticle> findForUpdate(@Param("id") Long id);

    @org.springframework.data.jpa.repository.EntityGraph(attributePaths = "author")
    List<InfoArticle> findAllByOrderBySourceDateDescIdDesc();

    @org.springframework.data.jpa.repository.EntityGraph(attributePaths = "author")
    List<InfoArticle> findByCategoryOrderBySourceDateDescIdDesc(InfoCategory category);

    List<InfoArticle> findByAuthor_IdOrderBySourceDateDescIdDesc(Long authorId);

    @Query("""
            SELECT CASE WHEN COUNT(a) > 0 THEN true ELSE false END
            FROM InfoArticle a
            WHERE a.content LIKE CONCAT('%', :needle, '%')
               OR a.imageUrl LIKE CONCAT('%', :needle, '%')
            """)
    boolean existsByContentOrImageReference(@Param("needle") String needle);
}
