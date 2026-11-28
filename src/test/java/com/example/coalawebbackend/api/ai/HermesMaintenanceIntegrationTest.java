package com.example.coalawebbackend.api.ai;

import static org.assertj.core.api.Assertions.*;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.authentication;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.example.coalawebbackend.api.ai.service.HermesContentSnapshot;
import com.example.coalawebbackend.api.ai.service.HermesMaintenanceService;
import com.example.coalawebbackend.domain.board.entity.Board;
import com.example.coalawebbackend.domain.board.entity.BoardType;
import com.example.coalawebbackend.domain.board.repository.BoardRepository;
import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.knowledge.entity.AgentContentReview;
import com.example.coalawebbackend.domain.knowledge.repository.AgentContentReviewRepository;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.post.repository.PostRepository;
import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class HermesMaintenanceIntegrationTest {
    @Autowired MockMvc mvc;
    @Autowired HermesContentSnapshot snapshots;
    @Autowired HermesMaintenanceService maintenance;
    @Autowired AgentContentReviewRepository reviews;
    @Autowired UserRepository users;
    @Autowired BoardRepository boards;
    @Autowired PostRepository posts;
    @Autowired CommentRepository comments;
    @Autowired InfoArticleRepository info;
    private final ObjectMapper mapper = new ObjectMapper();

    @Test
    void officialVectorBrandIsPublicAndDoesNotRequireAnAccount() throws Exception {
        mvc.perform(get("/api/brand/jbnu.svg")).andExpect(status().isOk())
                .andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.content()
                        .contentTypeCompatibleWith("image/svg+xml"));
    }

    @Test
    void managementRoutesRequireARealModerator() throws Exception {
        mvc.perform(get("/api/admin/ai-maintenance/reviews")).andExpect(status().isUnauthorized());
        User member = user(UserRole.USER);
        var authentication = authentication(new UsernamePasswordAuthenticationToken(member.getId().toString(), null, List.of()));
        mvc.perform(get("/api/admin/ai-maintenance/reviews").with(authentication)).andExpect(status().isForbidden());
        mvc.perform(post("/api/admin/ai-maintenance/reviews/unknown/decision").with(authentication)
                .contentType(MediaType.APPLICATION_JSON).content("{\"action\":\"HIDE\",\"expectedHash\":\"" + "a".repeat(64) + "\",\"reason\":\"test moderation\"}"))
                .andExpect(status().isForbidden());
    }

    @Test
    void anonymousIdentityAndHiddenThreadsNeverEnterTheModelSnapshot() throws Exception {
        User author = user(UserRole.USER);
        Post post = thread(author, BoardType.ANONYMOUS);
        Comment parent = comments.saveAndFlush(Comment.create(post, author, "검수할 공개 댓글"));
        Comment child = comments.saveAndFlush(Comment.createReply(post, author, parent, "대댓글"));
        String json = mapper.writeValueAsString(snapshots.document(parent));
        assertThat(json).doesNotContain(author.getEmail(), author.getName(), "userId", "authorId");
        parent.hide();
        assertThat(snapshots.document(parent)).isNull();
        assertThat(snapshots.document(child)).isNull();
    }

    @Test
    void changedContentInvalidatesAHideDecisionWithoutChangingTheComment() {
        User member = user(UserRole.USER);
        Comment comment = comments.saveAndFlush(Comment.create(thread(member, BoardType.NORMAL), member, "원래 댓글 내용"));
        var document = snapshots.document(comment);
        var report = report(document, "REVIEW", "원래 댓글 내용");
        var review = save(document, report);
        comment.update("작성자가 새로 수정한 댓글");
        var result = maintenance.decide(user(UserRole.STAFF), review.getId(), "HIDE", document.documentHash(), "검수 이후 변경 확인", null);
        assertThat(result.get("status")).isEqualTo("STALE");
        assertThat(comment.isVisible()).isTrue();
    }

    @Test
    void verifiedReplyUsesTheBotAccountAndRepeatedDecisionsCannotPostTwice() {
        User member = user(UserRole.USER);
        Comment parent = comments.saveAndFlush(Comment.create(thread(member, BoardType.NORMAL), member, "코라, 접수 마감이 언제인가요?"));
        var document = snapshots.document(parent);
        var report = report(document, "REPLY", "접수 마감이 언제인가요?");
        String reply = "본문에 따르면 접수 마감은 2026년 12월 1일입니다.";
        report.put("reply", reply);
        report.putArray("evidence").addObject().put("url", "").put("quote", "접수 마감은 2026년 12월 1일입니다.");
        verification(report, document, reply);
        maintenance.validate(report, document);
        var review = save(document, report);
        User moderator = user(UserRole.STAFF);
        var first = maintenance.decide(moderator, review.getId(), "REPLY", document.documentHash(), "본문 근거 답변 확인", null);
        var second = maintenance.decide(moderator, review.getId(), "REPLY", document.documentHash(), "같은 요청 재전송", null);
        assertThat(first).isEqualTo(second);
        var replies = comments.findByPost_PostIdOrderByCreatedAtAsc(parent.getPost().getPostId()).stream().filter(c -> c.getParent() != null).toList();
        assertThat(replies).hasSize(1);
        assertThat(replies.getFirst().getUser().getEmail()).isEqualTo("kora-bot@coala.invalid");
        assertThat(replies.getFirst().getContent()).startsWith("[코라 AI 답변]").contains("근거:");
    }

    @Test
    void tamperingWithAVerifiedReplyPreventsPosting() {
        User member = user(UserRole.USER);
        Comment parent = comments.saveAndFlush(Comment.create(thread(member, BoardType.NORMAL), member, "코라, 마감일 질문입니다"));
        var document = snapshots.document(parent);
        var report = report(document, "REPLY", "마감일 질문입니다");
        report.put("reply", "근거 없는 변경된 답변");
        report.putArray("evidence").addObject().put("url", "").put("quote", "접수 마감은 2026년 12월 1일입니다.");
        verification(report, document, "검증 당시 다른 답변");
        var review = save(document, report);
        assertThatThrownBy(() -> maintenance.decide(user(UserRole.STAFF), review.getId(), "REPLY", document.documentHash(), "위조된 수정안 검사", null))
                .isInstanceOf(IllegalArgumentException.class);
        assertThat(comments.countByPost_PostId(parent.getPost().getPostId())).isEqualTo(1);
    }

    @Test
    void botCannotExecuteEvenAVerifiedInvitedReply() {
        User member = user(UserRole.USER);
        Post post = thread(member, BoardType.NORMAL);
        Comment invited = comments.saveAndFlush(Comment.create(post, member, "코라, 접수 마감이 언제인가요?"));
        saveReply(invited);
        var document = snapshots.document(invited);
        assertThatThrownBy(() -> maintenance.decide(member, HermesMaintenanceService.reviewId(document, date()),
                "REPLY", document.documentHash(), "자동 실행 시도", null)).isInstanceOf(RuntimeException.class);
        assertThat(comments.countByPost_PostId(post.getPostId())).isEqualTo(1);
    }

    @Test
    void humanEditsRemoveBotArticlesFromCopyediting() {
        User bot = users.findByEmail("kora-bot@coala.invalid").orElseGet(() -> users.saveAndFlush(User.builder()
                .email("kora-bot@coala.invalid").password("test").name("코라").githubId("kora-test")
                .studentId("kora-test").department("CS").academicStatus(AcademicStatus.ENROLLED).verified(true).role(UserRole.USER).build()));
        InfoArticle article = info.saveAndFlush(InfoArticle.builder().author(bot).category(InfoCategory.NEWS).tag("공지")
                .title("봇 작성 글").meta("일반").sourceName("코라").sourceDate(LocalDate.now()).content("코라봇이 작성한 본문입니다.").imageUrl("").build());
        assertThat(snapshots.document(article).managed()).isTrue();
        article.update(InfoCategory.NEWS, "공지", article.getTitle(), "일반", "코라", LocalDate.now(), "사람이 직접 수정한 문장입니다.", "");
        assertThat(snapshots.document(article).managed()).isFalse();
        Post post = thread(bot, BoardType.NORMAL);
        assertThat(snapshots.document(post).managed()).isTrue();
        post.update(post.getTitle(), "사람이 직접 수정한 게시글입니다.");
        assertThat(snapshots.document(post).managed()).isFalse();
    }

    @Test
    void editorialImportOnlyCreatesAdminNotificationsAndRejectsHumanArticles() throws Exception {
        User bot = users.findByEmail("kora-bot@coala.invalid").orElseGet(() -> users.saveAndFlush(User.builder()
                .email("kora-bot@coala.invalid").password("test").name("코라").githubId("kora-editor")
                .studentId("kora-editor").department("CS").academicStatus(AcademicStatus.ENROLLED).verified(true).role(UserRole.USER).build()));
        var folder = java.nio.file.Path.of("build/test-contests/editorial/reviews");
        java.nio.file.Files.createDirectories(folder);
        var paths = new java.util.ArrayList<java.nio.file.Path>();
        try {
            for (User author : List.of(bot, user(UserRole.USER))) {
                InfoArticle article = info.saveAndFlush(InfoArticle.builder().author(author).category(InfoCategory.NEWS).tag("공지")
                        .title("윤문 검수 글").meta("일반").sourceName("작성자").sourceDate(LocalDate.now()).content("학회 채택 기록이며 출판 완료를 뜻하지 않는다.").imageUrl("").build());
                var document = snapshots.document(article);
                ObjectNode proposal = mapper.createObjectNode();
                proposal.put("kind", "INFO").put("targetId", document.targetId()).put("documentHash", document.documentHash())
                        .put("before", document.content()).put("after", "학회에 채택됐다.").put("state", "ready").put("model", "test-model");
                proposal.putArray("edits").addObject().put("before", document.content()).put("after", "학회에 채택됐다.").put("reason", "자연스러운 표현");
                var path = folder.resolve(HermesContentSnapshot.hash(document.targetId()) + ".json"); paths.add(path);
                mapper.writeValue(path.toFile(), proposal);
                maintenance.importReviews();
                String id = HermesContentSnapshot.hash("editorial\nINFO\n" + document.targetId() + "\n" + document.documentHash());
                assertThat(reviews.existsById(id)).isEqualTo(author == bot);
                assertThat(article.getContent()).isEqualTo(document.content());
                if (author == bot) { assertThat(reviews.findById(id).orElseThrow().getStatus()).isEqualTo("PENDING"); }
            }
            var moderator = user(UserRole.STAFF);
            assertThat(maintenance.list(moderator, "PENDING", 0)).anySatisfy(row -> {
                assertThat(row.get("title")).isEqualTo("윤문 검수 글");
                assertThat(row.get("managed")).isEqualTo(true);
            });
        } finally { for (var path : paths) { java.nio.file.Files.deleteIfExists(path); } }
    }

    private void saveReply(Comment parent) {
        var document = snapshots.document(parent);
        var report = report(document, "REPLY", "접수 마감이 언제인가요?");
        String reply = "본문에 따르면 접수 마감은 2026년 12월 1일입니다.";
        report.put("reply", reply);
        report.putArray("evidence").addObject().put("url", "").put("quote", "접수 마감은 2026년 12월 1일입니다.");
        verification(report, document, reply);
        save(document, report);
    }

    @Test
    void inventedQuotesAndEditsToAnotherMembersArticleAreRejected() {
        User member = user(UserRole.USER);
        InfoArticle article = info.saveAndFlush(InfoArticle.builder().author(member).category(InfoCategory.NEWS).tag("공지")
                .title("회원 작성 글").meta("일반").sourceName("회원").sourceDate(LocalDate.now()).content("회원이 직접 작성한 본문입니다.").imageUrl("").build());
        var document = snapshots.document(article);
        var invalid = report(document, "REVIEW", "원문에 존재하지 않는 내용");
        assertThatThrownBy(() -> maintenance.validate(invalid, document)).isInstanceOf(IllegalArgumentException.class);
        var report = report(document, "CORRECT", "회원이 직접 작성한 본문입니다.");
        report.putObject("patch").put("before", article.getContent()).put("after", "모델이 바꾸려는 내용");
        ObjectNode correction = report;
        assertThatThrownBy(() -> maintenance.validate(correction, document)).isInstanceOf(IllegalArgumentException.class);
    }

    private ObjectNode report(HermesContentSnapshot.Document document, String recommendation, String quote) {
        ObjectNode report = mapper.createObjectNode();
        report.put("version", 1).put("kind", document.kind()).put("targetId", document.targetId()).put("documentHash", document.documentHash())
                .put("asOfDate", date()).put("model", "test-model").put("recommendation", recommendation).put("summary", "검수 근거 확인 결과");
        report.putArray("issues").addObject().put("type", "QUESTION").put("quote", quote).put("detail", "본문을 확인하여 검토합니다.");
        return report;
    }
    private void verification(ObjectNode report, HermesContentSnapshot.Document document, String proposal) {
        report.putObject("verification").put("approved", true).put("documentHash", document.documentHash()).put("proposalHash", HermesContentSnapshot.hash(proposal));
    }
    private AgentContentReview save(HermesContentSnapshot.Document document, ObjectNode report) {
        return reviews.saveAndFlush(new AgentContentReview(HermesMaintenanceService.reviewId(document, date()), document.kind(), document.targetId(), document.documentHash(),
                report.path("recommendation").asText(), "test-model", report.toString()));
    }
    private String date() { return LocalDate.now(ZoneId.of("Asia/Seoul")).toString(); }
    private User user(UserRole role) {
        String id = UUID.randomUUID().toString();
        return users.saveAndFlush(User.builder().email(id + "@example.test").password("test-only")
                .name("Private " + id).githubId(id).studentId(id.substring(0, 18)).department("CS")
                .academicStatus(AcademicStatus.ENROLLED).verified(true).role(role).build());
    }
    private Post thread(User author, BoardType type) {
        Board board = boards.saveAndFlush(Board.builder().name("board-" + UUID.randomUUID()).user(author).type(type).categoryKey("free").isActive(true).build());
        return posts.saveAndFlush(Post.create("모집 안내", "접수 마감은 2026년 12월 1일입니다.", board, author));
    }
}
