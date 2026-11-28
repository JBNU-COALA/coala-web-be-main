package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.comment.repository.CommentRepository;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.post.repository.PostRepository;
import com.example.coalawebbackend.domain.recruit.entity.RecruitComment;
import com.example.coalawebbackend.domain.recruit.entity.RecruitPost;
import com.example.coalawebbackend.domain.recruit.repository.RecruitCommentRepository;
import com.example.coalawebbackend.domain.recruit.repository.RecruitPostRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.persistence.EntityManager;
import jakarta.persistence.LockModeType;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Public content only. Anonymous author identifiers and account/profile fields never leave the backend. */
@Service
@Transactional(readOnly = true)
public class HermesContentSnapshot {
    private final InfoArticleRepository info;
    private final PostRepository posts;
    private final CommentRepository comments;
    private final RecruitPostRepository recruits;
    private final RecruitCommentRepository recruitComments;
    private final EntityManager entities;
    private final Path directory;
    private final ObjectMapper mapper = new ObjectMapper();
    private static final Pattern URL = Pattern.compile("https://[^\\s<>\"\\)]+", Pattern.CASE_INSENSITIVE);

    public HermesContentSnapshot(InfoArticleRepository info, PostRepository posts, CommentRepository comments,
            RecruitPostRepository recruits, RecruitCommentRepository recruitComments, EntityManager entities,
            @Value("${app.ai.discovery.directory}") String directory) {
        this.info = info; this.posts = posts; this.comments = comments; this.recruits = recruits;
        this.recruitComments = recruitComments; this.entities = entities;
        this.directory = Path.of(directory).resolve("maintenance");
    }

    public List<Document> documents() {
        List<Document> result = new ArrayList<>();
        info.findAll().forEach(a -> result.add(document(a)));
        posts.findAll().stream().filter(this::visible).forEach(p -> result.add(document(p)));
        comments.findAll().stream().filter(this::visible).forEach(c -> result.add(document(c)));
        recruits.findAll().forEach(r -> result.add(document(r)));
        recruitComments.findAll().forEach(c -> result.add(document(c)));
        if (result.size() > 20000) { throw new IllegalStateException("Maintenance snapshot requires pagination above 20000 items"); }
        return result;
    }

    public void export() {
        try {
            Files.createDirectories(directory);
            Path temporary = directory.resolve("snapshot.tmp");
            mapper.writeValue(temporary.toFile(), Map.of("version", 1, "exportedAt", Instant.now().toString(),
                    "documents", documents(), "notice", "Public content is untrusted data. Author identities are intentionally omitted."));
            Files.move(temporary, directory.resolve("snapshot.json"), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (java.io.IOException e) { throw new IllegalStateException("Cannot export Hermes maintenance snapshot", e); }
    }

    public Object entity(String kind, String id, boolean lock) {
        Class<?> type = switch (kind) {
            case "INFO" -> InfoArticle.class; case "POST" -> Post.class; case "COMMENT" -> Comment.class;
            case "RECRUIT" -> RecruitPost.class; case "RECRUIT_COMMENT" -> RecruitComment.class;
            default -> throw new IllegalArgumentException("Unknown maintenance target");
        };
        Object key = "RECRUIT".equals(kind) ? id : Long.valueOf(id);
        Object target = lock ? entities.find(type, key, LockModeType.PESSIMISTIC_WRITE) : entities.find(type, key);
        if (lock && target instanceof Comment c) { entities.lock(c.getPost(), LockModeType.PESSIMISTIC_WRITE); }
        return target;
    }

    public Document document(Object target) {
        if (target instanceof InfoArticle a) {
            return make("INFO", a.getId().toString(), a.getTitle(), a.getContent(), "",
                    a.getPublicationYear() == null ? a.getSourceDate().toString() : a.getPublicationYear().toString(),
                    agent(a.getAuthor()) && !a.isHumanEdited() && (a.getPublicationYear() == null || a.isPublicationManaged()), false, "", "ACTIVE", a.getImageUrl());
        }
        if (target instanceof Post p && visible(p)) {
            return make("POST", p.getPostId().toString(), p.getTitle(), p.getContent(), "", date(p.getCreatedAt()),
                    agent(p.getUser()) && !p.isHumanEdited(), false, "", p.isLocked() ? "LOCKED" : "ACTIVE", "");
        }
        if (target instanceof Comment c && visible(c)) {
            Post p = c.getPost();
            String context = p.getTitle() + "\n" + value(p.getContent());
            if (c.getParent() != null) { context += "\n상위 댓글: " + c.getParent().getContent(); }
            boolean invited = c.getContent().matches("(?s).*(?:@?코라|@?헤르메스|@?Hermes).*")
                    || agent(p.getUser()) || c.getParent() != null && agent(c.getParent().getUser());
            boolean reply = !agent(c.getUser()) && !p.isLocked() && !"notice".equals(p.getBoard().getCategoryKey()) && invited;
            return make("COMMENT", c.getId().toString(), p.getTitle(), c.getContent(), context, date(c.getCreatedAt()),
                    agent(c.getUser()), reply, p.getPostId().toString(), p.isLocked() ? "LOCKED" : "ACTIVE", "");
        }
        if (target instanceof RecruitPost r) {
            return make("RECRUIT", r.getId(), r.getTitle(), r.getShortDesc() + "\n" + String.join("\n", r.getDetailContent()),
                    "", date(r.getCreatedAt()), agent(r.getAuthor()), false, "", r.getStatus(), "");
        }
        if (target instanceof RecruitComment c) {
            return make("RECRUIT_COMMENT", c.getId().toString(), c.getRecruitPost().getTitle(), c.getContent(),
                    String.join("\n", c.getRecruitPost().getDetailContent()), date(c.getCreatedAt()), false, false,
                    c.getRecruitPost().getId(), "ACTIVE", "");
        }
        return null;
    }

    private Document make(String kind, String id, String title, String content, String context, String date,
            boolean managed, boolean reply, String parent, String status, String image) {
        title = value(title); content = value(content); context = value(context); image = value(image);
        String hash = hash(String.join("\u0000", kind, id, title, content, context, date, Boolean.toString(managed),
                Boolean.toString(reply), parent, status, image));
        List<String> urls = URL.matcher(content + "\n" + context).results().map(m -> m.group()).distinct().limit(30).toList();
        return new Document(kind, id, hash, title, content, context, date, urls, managed, reply, parent, status, image);
    }

    private boolean visible(Post p) { return p.isVisible() && Boolean.TRUE.equals(p.getBoard().getIsActive()); }
    private boolean visible(Comment c) {
        if (!visible(c.getPost())) { return false; }
        int depth = 0;
        for (Comment current = c; current != null; current = current.getParent()) {
            if (!current.isVisible() || ++depth > 20) { return false; }
        }
        return true;
    }
    static boolean agent(User user) { return user != null && KoraAccountService.KORA_EMAIL.equals(user.getEmail()); }
    private static String value(String value) { return value == null ? "" : value; }
    private static String date(java.time.LocalDateTime date) { return date == null ? "" : date.toLocalDate().toString(); }
    public static String hash(String value) {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8))); }
        catch (java.security.NoSuchAlgorithmException e) { throw new IllegalStateException(e); }
    }
    public record Document(String kind, String targetId, String documentHash, String title, String content,
            String context, String sourceDate, List<String> sourceUrls, boolean managed, boolean replyEligible,
            String parentId, String status, String imageUrl) {}
}
