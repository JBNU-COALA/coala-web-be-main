package com.example.coalawebbackend.api.info;

import static org.assertj.core.api.Assertions.assertThat;

import com.example.coalawebbackend.api.info.service.InfoArticleService;
import com.example.coalawebbackend.api.notification.service.NotificationService;
import com.example.coalawebbackend.common.view.ViewCountService;
import com.example.coalawebbackend.domain.attachment.entity.Attachment;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentStatus;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentTargetType;
import com.example.coalawebbackend.domain.attachment.entity.FileCategory;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoArticleBookmark;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.infolike.entity.InfoArticleLike;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.infra.storage.FileStorage;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import jakarta.persistence.EntityManager;
import java.time.LocalDate;
import org.hibernate.SessionFactory;
import org.hibernate.stat.Statistics;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@DataJpaTest(showSql = false, properties = "spring.jpa.properties.hibernate.generate_statistics=true")
@Import({InfoArticleService.class, AttachmentService.class})
class InfoArticleListQueryTest {
    @Autowired EntityManager entityManager;
    @Autowired InfoArticleService service;
    @MockitoBean PermissionService permissions;
    @MockitoBean ContentSafetyService contentSafety;
    @MockitoBean NotificationService notifications;
    @MockitoBean MarkdownArchiveService archive;
    @MockitoBean ViewCountService views;
    @MockitoBean FileStorage storage;
    private Long userId;
    private Long newestId;
    private Long attachmentId;
    private Statistics statistics;

    @BeforeEach void seed() {
        User author = user("author");
        User viewer = user("viewer");
        userId = viewer.getId();
        for (int i = 0; i < 24; i++) {
            InfoArticle article = InfoArticle.builder().category(InfoCategory.NEWS).tag("News")
                    .title("Article " + i).meta("Summary").sourceName("Source")
                    .sourceDate(LocalDate.of(2026, 1, 1).plusDays(i)).author(author)
                    .content("Original content").imageUrl("").build();
            entityManager.persist(article);
            if (i == 23) {
                newestId = article.getId();
                entityManager.persist(new InfoArticleBookmark(viewer, article));
                entityManager.persist(InfoArticleLike.create(viewer, article));
                entityManager.persist(InfoArticleLike.create(author, article));
                attachmentId = attachment(author, article, AttachmentStatus.ACTIVE).getId();
                attachment(author, article, AttachmentStatus.DELETED);
            }
        }
        entityManager.flush();
        entityManager.clear();
        statistics = entityManager.getEntityManagerFactory().unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
    }

    @Test void anonymousListUsesFourQueriesAndKeepsCountsContentAndAttachments() {
        var result = service.getArticles("all", null);
        assertThat(result).hasSize(24);
        var newest = result.getFirst();
        assertThat(newest.id()).isEqualTo(newestId);
        assertThat(newest.content()).isEqualTo("Original content");
        assertThat(newest.authorName()).isEqualTo("author");
        assertThat(newest.attachmentIds()).containsExactly(attachmentId);
        assertThat(newest.thumbnailAttachmentId()).isEqualTo(attachmentId);
        assertThat(newest.bookmarkCount()).isEqualTo(1);
        assertThat(newest.likeCount()).isEqualTo(2);
        assertThat(newest.likedByMe()).isFalse();
        assertThat(newest.bookmarkedByMe()).isFalse();
        assertThat(result.getLast().likeCount()).isZero();
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(4);
    }

    @Test void authenticatedListPreservesPersonalFlagsWithoutPerArticleQueries() {
        var result = service.getArticles("news", "Article", userId.toString());
        assertThat(result.getFirst().likedByMe()).isTrue();
        assertThat(result.getFirst().bookmarkedByMe()).isTrue();
        assertThat(result.getLast().likedByMe()).isFalse();
        assertThat(result.getLast().bookmarkedByMe()).isFalse();
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(6);
    }

    @Test void emptySearchSkipsRelatedQueries() {
        assertThat(service.getArticles("all", "no matching article")).isEmpty();
        assertThat(statistics.getPrepareStatementCount()).isEqualTo(1);
    }

    private User user(String name) {
        User user = User.builder().name(name).email(name + "@example.invalid").password("test")
                .githubId(name).studentId(name).department("CS").academicStatus(AcademicStatus.ENROLLED).build();
        entityManager.persist(user);
        return user;
    }

    private Attachment attachment(User author, InfoArticle article, AttachmentStatus status) {
        Attachment attachment = Attachment.builder().uploader(author).targetType(AttachmentTargetType.INFO_ARTICLE)
                .targetId(article.getId()).fileCategory(FileCategory.IMAGE).originalName("image.png")
                .storedName("image.png").storagePath("test/image.png").contentType("image/png")
                .fileSize(10).representative(true).status(status).build();
        entityManager.persist(attachment);
        return attachment;
    }
}
