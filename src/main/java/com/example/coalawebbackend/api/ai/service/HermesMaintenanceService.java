package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.comment.dto.CreateCommentRequest;
import com.example.coalawebbackend.api.moderation.service.ModerationService;
import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.comment.service.CommentService;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.knowledge.entity.AgentContentReview;
import com.example.coalawebbackend.domain.knowledge.repository.AgentContentReviewRepository;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Durable proposals, exact-content preconditions and narrowly scoped operations shared by any model. */
@Service
@Slf4j
public class HermesMaintenanceService {
    private final AgentContentReviewRepository reviews;
    private final HermesContentSnapshot snapshots;
    private final PermissionService permissions;
    private final CommentService comments;
    private final CommentRepository commentRows;
    private final ModerationService moderation;
    private final ContentSafetyService safety;
    private final MarkdownArchiveService archive;
    private final KoraAccountService kora;
    private final Path root;
    @jakarta.persistence.PersistenceContext
    private jakarta.persistence.EntityManager entities;
    private final ObjectMapper mapper = new ObjectMapper();
    private static final Set<String> RECOMMENDATIONS = Set.of("KEEP", "REVIEW", "REPLY", "CORRECT", "ESCALATE");
    private static final Set<String> ISSUES = Set.of("MISSING_SOURCE", "UNSUPPORTED_CLAIM", "STALE_NOTICE", "BROKEN_MEDIA",
            "SPAM", "ABUSE", "QUESTION", "DUPLICATE", "PROMPT_INJECTION", "OTHER");

    public HermesMaintenanceService(AgentContentReviewRepository reviews, HermesContentSnapshot snapshots,
            PermissionService permissions, CommentService comments, CommentRepository commentRows,
            ModerationService moderation, ContentSafetyService safety, MarkdownArchiveService archive,
            KoraAccountService kora, @Value("${app.ai.discovery.directory}") String directory) {
        this.reviews = reviews; this.snapshots = snapshots; this.permissions = permissions;
        this.comments = comments; this.commentRows = commentRows; this.moderation = moderation;
        this.safety = safety; this.archive = archive; this.kora = kora; this.root = Path.of(directory);
    }

    @Transactional
    public int importReviews() {
        Path directory = root.resolve("maintenance/reviews");
        if (!Files.isDirectory(directory)) { return importEditorial(); }
        int count = 0;
        try (var paths = Files.list(directory)) {
            for (Path path : paths.filter(p -> p.getFileName().toString().matches("[a-f0-9]{64}\\.json")).sorted().limit(20000).toList()) {
                String id = path.getFileName().toString().replace(".json", "");
                if (reviews.existsById(id)) { continue; }
                try {
                    if (Files.size(path) > 1000000) { continue; }
                    JsonNode report = mapper.readTree(path.toFile());
                    HermesContentSnapshot.Document document = snapshots.document(snapshots.entity(
                            report.path("kind").asText(), report.path("targetId").asText(), false));
                    validate(report, document);
                    require(id.equals(reviewId(document, report.path("asOfDate").asText())));
                    reviews.save(new AgentContentReview(id, document.kind(), document.targetId(), document.documentHash(),
                            report.path("recommendation").asText(), required(report, "model", 1, 100), report.toString()));
                    count++;
                } catch (java.io.IOException | IllegalArgumentException | java.time.DateTimeException e) {
                    log.debug("Rejected maintenance report {}: {}", id, e.getClass().getSimpleName());
                }
            }
        } catch (java.io.IOException e) { log.warn("Cannot list Hermes maintenance reports"); }
        if (count > 0) { log.info("Imported {} Hermes content reviews", count); }
        return count + importEditorial();
    }

    // Importing a proposal only creates an admin notification; it cannot alter public content.
    private int importEditorial() {
        Path directory = root.resolve("editorial/reviews");
        if (!Files.isDirectory(directory)) { return 0; }
        int count = 0;
        try (var paths = Files.list(directory)) {
            for (Path path : paths.filter(p -> p.getFileName().toString().matches("[a-f0-9]{64}\\.json")).sorted().limit(20000).toList()) {
                try {
                    if (Files.size(path) > 1000000) { continue; }
                    JsonNode proposal = mapper.readTree(path.toFile());
                    require("INFO".equals(proposal.path("kind").asText()));
                    var document = snapshots.document(snapshots.entity("INFO", proposal.path("targetId").asText(), false));
                    require(document != null && document.managed());
                    require(document.documentHash().equals(proposal.path("documentHash").asText()));
                    require(document.content().equals(required(proposal, "before", 1, 300000)));
                    required(proposal, "after", 1, 300000);
                    require(proposal.path("edits").isArray() && proposal.path("edits").size() <= 12);
                    if (proposal.path("edits").isEmpty()) { continue; }
                    require(Set.of("ready", "held").contains(proposal.path("state").asText()));
                    String id = HermesContentSnapshot.hash("editorial\n" + document.kind() + "\n" + document.targetId() + "\n" + document.documentHash());
                    if (reviews.existsById(id)) { continue; }
                    var report = mapper.createObjectNode();
                    report.put("version", 1).put("category", "EDITORIAL").put("title", document.title())
                            .put("asOfDate", java.time.LocalDate.now(java.time.ZoneId.of("Asia/Seoul")).toString())
                            .put("summary", "코라봇이 작성한 글의 한국어 표현을 검토했습니다.");
                    report.set("editorial", proposal);
                    reviews.save(new AgentContentReview(id, "INFO", document.targetId(), document.documentHash(),
                            "REVIEW", required(proposal, "model", 1, 100), report.toString()));
                    count++;
                } catch (java.io.IOException | IllegalArgumentException e) {
                    log.debug("Rejected editorial proposal {}", path.getFileName());
                }
            }
        } catch (java.io.IOException e) { log.warn("Cannot list Hermes editorial proposals"); }
        return count;
    }

    public void validate(JsonNode report, HermesContentSnapshot.Document document) {
        require(document != null && report.path("version").asInt() == 1);
        java.time.LocalDate date = java.time.LocalDate.parse(required(report, "asOfDate", 10, 10));
        java.time.LocalDate today = java.time.LocalDate.now(java.time.ZoneId.of("Asia/Seoul"));
        require(!date.isAfter(today) && !date.isBefore(today.minusDays(7)));
        require(document.documentHash().equals(report.path("documentHash").asText()));
        require(document.kind().equals(report.path("kind").asText()) && document.targetId().equals(report.path("targetId").asText()));
        require(RECOMMENDATIONS.contains(report.path("recommendation").asText()));
        required(report, "summary", 3, 1500);
        require(report.path("issues").isArray() && report.path("issues").size() <= 12);
        String input = document.title() + "\n" + document.content() + "\n" + document.context();
        for (JsonNode issue : report.path("issues")) {
            require(ISSUES.contains(issue.path("type").asText()));
            require(compact(input).contains(compact(required(issue, "quote", 1, 150))));
            required(issue, "detail", 3, 700);
        }
        require(!"KEEP".equals(report.path("recommendation").asText()) || report.path("issues").isEmpty());
        require("KEEP".equals(report.path("recommendation").asText()) || !report.path("issues").isEmpty());
        if ("CORRECT".equals(report.path("recommendation").asText())) {
            require(document.managed());
            required(report.path("patch"), "before", 8, 2500);
            required(report.path("patch"), "after", 1, 2500);
        }
        if ("REPLY".equals(report.path("recommendation").asText())) {
            require("COMMENT".equals(document.kind()));
            required(report, "reply", 5, 2000);
        }
    }

    @Transactional(readOnly = true)
    public List<Map<String, Object>> list(User actor, String status, int page) {
        permissions.assertModerator(actor);
        require(Set.of("PENDING", "CHECKED", "APPLIED", "DISMISSED", "STALE").contains(status) && page >= 0 && page <= 10000);
        return reviews.findByStatusOrderByCreatedAtAsc(status, PageRequest.of(page, 50)).stream().map(review -> {
            var document = snapshots.document(snapshots.entity(review.getTargetType(), review.getTargetId(), false));
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("id", review.getId()); row.put("kind", review.getTargetType()); row.put("targetId", review.getTargetId());
            row.put("sourceHash", review.getSourceHash()); row.put("status", review.getStatus());
            row.put("recommendation", review.getRecommendation()); row.put("createdAt", review.getCreatedAt());
            row.put("title", document == null ? "삭제되었거나 비공개인 글" : document.title());
            row.put("managed", document != null && document.managed());
            row.put("stale", !"APPLIED".equals(review.getStatus()) && (document == null || !document.documentHash().equals(review.getSourceHash())));
            row.put("review", read(review.getReviewJson()));
            row.put("receipt", read(review.getReceiptJson() == null ? "{}" : review.getReceiptJson()));
            return row;
        }).toList();
    }

    @Transactional
    public Map<String, Object> decide(User actor, String id, String action, String expectedHash, String reason,
            HttpServletRequest request) {
        permissions.assertModerator(actor);
        return execute(actor, id, action, expectedHash, reason, request);
    }

    private Map<String, Object> execute(User actor, String id, String action, String expectedHash, String reason,
            HttpServletRequest request) {
        // Only an authenticated moderator can reach this operation.
        if ("REPLY".equals(action)) { entities.lock(kora.getOrCreate(), jakarta.persistence.LockModeType.PESSIMISTIC_WRITE); }
        require(reason != null && reason.strip().length() >= 3 && reason.length() <= 500);
        AgentContentReview review = reviews.findForUpdate(id).orElseThrow(() -> new IllegalArgumentException("Unknown review"));
        require(review.getSourceHash().equals(expectedHash));
        if (!"PENDING".equals(review.getStatus())) { return result(review); }
        Object target = snapshots.entity(review.getTargetType(), review.getTargetId(), true);
        HermesContentSnapshot.Document current = snapshots.document(target);
        if (current == null || !current.documentHash().equals(expectedHash)) {
            review.finish("STALE", json(Map.of("action", action, "reason", "Content changed; request a new review")));
            return result(review);
        }
        permissions.assertModerator(actor);
        JsonNode report = read(review.getReviewJson());
        if (!"DISMISS".equals(action) && java.time.LocalDate.parse(report.path("asOfDate").asText())
                .isBefore(java.time.LocalDate.now(java.time.ZoneId.of("Asia/Seoul")).minusDays(3))) {
            review.finish("STALE", json(Map.of("action", action, "reason", "Review expired; request fresh source verification")));
            return result(review);
        }
        Map<String, Object> receipt = new LinkedHashMap<>();
        receipt.put("action", action); receipt.put("actorId", actor.getId()); receipt.put("at", Instant.now().toString());
        receipt.put("reason", reason); receipt.put("beforeHash", current.documentHash());
        switch (action) {
            case "DISMISS" -> review.finish("DISMISSED", json(receipt));
            case "HIDE" -> {
                if (target instanceof Comment c) { moderation.hideComment(actor, c.getId(), reason, request); }
                else if (target instanceof Post p) { moderation.hidePost(actor, p.getPostId(), reason, request); }
                else { throw new IllegalArgumentException("This target does not support hiding"); }
                review.finish("APPLIED", json(receipt));
            }
            case "REPLY" -> {
                require(target instanceof Comment && "REPLY".equals(review.getRecommendation()));
                verifyProposal(report, current);
                Comment parent = (Comment) target;
                User bot = kora.getOrCreate();
                require(!HermesContentSnapshot.agent(parent.getUser()));
                boolean duplicate = commentRows.findByPost_PostIdOrderByCreatedAtAsc(parent.getPost().getPostId()).stream()
                        .anyMatch(c -> c.getParent() != null && c.getParent().getId().equals(parent.getId()) && HermesContentSnapshot.agent(c.getUser()));
                require(!duplicate);
                String text = "[코라 AI 답변]\n" + report.path("reply").asText() + evidenceFooter(report);
                require(text.length() <= 1000);
                safety.validateMarkdown(text);
                var response = comments.createComment(parent.getPost(), bot, new CreateCommentRequest(text, parent.getId()));
                receipt.put("commentId", response.getCommentId());
                review.finish("APPLIED", json(receipt));
            }
            case "CORRECT" -> {
                require(current.managed() && "CORRECT".equals(review.getRecommendation()));
                verifyProposal(report, current);
                String before = required(report.path("patch"), "before", 8, 2500);
                String after = required(report.path("patch"), "after", 1, 2500);
                String content = current.content();
                require(content.contains(before) && content.indexOf(before) == content.lastIndexOf(before));
                String changed = content.replace(before, after);
                // Keep every existing attachment/source link and the article's representative image.
                require(current.sourceUrls().stream().allMatch(changed::contains));
                var attachments = java.util.regex.Pattern.compile("/media/attachments/\\d+/download").matcher(content);
                require(attachments.results().allMatch(m -> changed.contains(m.group())));
                safety.validateMarkdown(changed);
                receipt.put("beforeContent", content); receipt.put("afterContent", changed);
                if (target instanceof InfoArticle article) {
                    article.reviseAutomatedContent(changed); archive.saveInfoArticleSnapshot(article);
                } else if (target instanceof Post post) { post.update(post.getTitle(), changed); }
                else { throw new IllegalArgumentException("This target does not support automated correction"); }
                receipt.put("afterHash", snapshots.document(target).documentHash());
                review.finish("APPLIED", json(receipt));
            }
            default -> throw new IllegalArgumentException("Unknown maintenance action");
        }
        return result(review);
    }

    private void verifyProposal(JsonNode report, HermesContentSnapshot.Document document) {
        JsonNode verification = report.path("verification");
        String proposal = "REPLY".equals(report.path("recommendation").asText()) ? report.path("reply").asText()
                : report.path("patch").path("before").asText() + "\u0000" + report.path("patch").path("after").asText();
        require(verification.path("approved").isBoolean() && verification.path("approved").asBoolean());
        require(document.documentHash().equals(verification.path("documentHash").asText()));
        require(HermesContentSnapshot.hash(proposal).equals(verification.path("proposalHash").asText()));
        require(report.path("evidence").isArray() && !report.path("evidence").isEmpty() && report.path("evidence").size() <= 3);
        var allowed = new java.util.HashSet<>(document.sourceUrls());
        for (JsonNode evidence : report.path("evidence")) { allowed.add(evidence.path("url").asText()); }
        var links = java.util.regex.Pattern.compile("https?://[^\\s<>\"\\)]+").matcher(proposal);
        require(links.results().allMatch(m -> allowed.contains(m.group())));
        for (JsonNode evidence : report.path("evidence")) {
            String quote = required(evidence, "quote", 3, 120);
            require(quote.strip().split("\\s+").length <= 12);
            String url = evidence.path("url").asText();
            String text;
            if (url.isEmpty()) { text = document.title() + "\n" + document.content() + "\n" + document.context(); }
            else {
                require(url.startsWith("https://") && url.length() <= 1000 && document.sourceUrls().contains(url));
                Path path = root.resolve("maintenance/evidence/" + HermesContentSnapshot.hash(url) + ".json");
                try {
                    require(Files.isRegularFile(path) && Files.size(path) <= 200000);
                    JsonNode source = mapper.readTree(path.toFile());
                    text = source.path("text").asText();
                    require(url.equals(source.path("url").asText()) && HermesContentSnapshot.hash(text).equals(evidence.path("textHash").asText()));
                } catch (java.io.IOException e) { throw new IllegalArgumentException("Missing source evidence", e); }
            }
            require(compact(text).contains(compact(quote)));
        }
    }

    private String evidenceFooter(JsonNode report) {
        StringBuilder text = new StringBuilder("\n\n근거:");
        for (JsonNode evidence : report.path("evidence")) {
            text.append("\n- “").append(evidence.path("quote").asText()).append("”");
            String url = evidence.path("url").asText();
            text.append(url.isEmpty() ? " (이 글의 본문·댓글)" : " · [원문](" + url + ")");
        }
        return text.toString();
    }

    @Transactional(readOnly = true)
    public void exportReceipts() {
        var rows = reviews.findTop500ByOrderByUpdatedAtDesc().stream().map(review -> {
            var receipt = mapper.createObjectNode();
            JsonNode saved = read(review.getReceiptJson() == null ? "{}" : review.getReceiptJson());
            for (String field : List.of("action", "commentId", "at", "beforeHash", "afterHash", "reason")) {
                if (saved.has(field)) { receipt.set(field, saved.get(field)); }
            }
            return Map.of("id", review.getId(), "kind", review.getTargetType(), "targetId", review.getTargetId(),
                    "status", review.getStatus(), "recommendation", review.getRecommendation(), "receipt", receipt);
        }).toList();
        try {
            Path directory = root.resolve("maintenance"); Files.createDirectories(directory);
            Path temporary = directory.resolve("decisions.tmp");
            mapper.writeValue(temporary.toFile(), Map.of("updatedAt", Instant.now().toString(), "decisions", rows));
            Files.move(temporary, directory.resolve("decisions.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING,
                    java.nio.file.StandardCopyOption.ATOMIC_MOVE);
        } catch (java.io.IOException e) { log.warn("Cannot export Hermes action receipts"); }
    }

    public static String reviewId(HermesContentSnapshot.Document document, String date) {
        return HermesContentSnapshot.hash(document.kind() + "\n" + document.targetId() + "\n" + document.documentHash() + "\n" + date);
    }
    private Map<String, Object> result(AgentContentReview review) { return Map.of("id", review.getId(), "status", review.getStatus(), "receipt", read(review.getReceiptJson() == null ? "{}" : review.getReceiptJson())); }
    private String json(Object value) { try { return mapper.writeValueAsString(value); } catch (java.io.IOException e) { throw new IllegalStateException(e); } }
    private JsonNode read(String value) { try { return mapper.readTree(value); } catch (java.io.IOException e) { throw new IllegalArgumentException("Invalid review JSON", e); } }
    private static String compact(String value) { return value.replaceAll("\\s+", ""); }
    private static String required(JsonNode node, String field, int min, int max) {
        require(node.path(field).isTextual()); String value = node.path(field).asText();
        require(value.strip().length() >= min && value.length() <= max); return value;
    }
    private static void require(boolean valid) { if (!valid) { throw new IllegalArgumentException("Maintenance precondition failed"); } }
}
