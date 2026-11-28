package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.attachment.entity.Attachment;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentStatus;
import com.example.coalawebbackend.domain.attachment.entity.AttachmentTargetType;
import com.example.coalawebbackend.domain.attachment.entity.FileCategory;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.infra.storage.FileStorage;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Slf4j
@Service
public class CollectedMediaImportService {
    private final InfoArticleRepository articles;
    private final AttachmentRepository attachments;
    private final FileStorage storage;
    private final MarkdownArchiveService archive;
    private final KoraAccountService kora;
    private final Path manifest;
    private final ObjectMapper mapper = new ObjectMapper().disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);
    private static final Map<String, String> TYPES = Map.of("jpg", "image/jpeg", "png", "image/png",
            "webp", "image/webp", "pdf", "application/pdf");

    public CollectedMediaImportService(InfoArticleRepository articles, AttachmentRepository attachments,
            FileStorage storage, MarkdownArchiveService archive, KoraAccountService kora,
            @Value("${app.ai.discovery.directory}") String directory) {
        this.articles = articles; this.attachments = attachments; this.storage = storage;
        this.archive = archive; this.kora = kora; this.manifest = Path.of(directory).resolve("media/manifest.json");
    }

    @Transactional
    public int importMedia() {
        if (!Files.isRegularFile(manifest)) { return 0; }
        try {
            if (Files.size(manifest) > 20_000_000) { throw new IllegalArgumentException("Media manifest too large"); }
            Manifest document = mapper.readValue(manifest.toFile(), Manifest.class);
            if (document.items() == null || document.items().size() > 10000) { return 0; }
            var author = kora.getOrCreate();
            List<InfoArticle> targets = articles.findByAuthor_IdOrderBySourceDateDescIdDesc(author.getId());
            int count = 0;
            for (Item item : document.items()) {
                if (item == null || item.assets() == null || item.assets().size() > 12) { continue; }
                for (InfoArticle target : targets) {
                    if (!matches(target, item)) { continue; }
                    // Share the lock used by user edits, so media imports do not race with manual saves.
                    InfoArticle article = articles.findForUpdate(target.getId()).orElseThrow();
                    if (article.isHumanEdited() || !matches(article, item)) { continue; }
                    String body = article.getContent();
                    String thumbnail = article.getImageUrl();
                    List<Attachment> active = attachments.findByTargetTypeAndTargetIdAndStatus(
                            AttachmentTargetType.INFO_ARTICLE, article.getId(), AttachmentStatus.ACTIVE);
                    boolean represented = active.stream().anyMatch(Attachment::isRepresentative);
                    int order = active.size();
                    int added = 0;
                    for (Asset asset : item.assets()) {
                        if (!valid(asset) || attachments.existsByTargetTypeAndTargetIdAndChecksum(
                                AttachmentTargetType.INFO_ARTICLE, article.getId(), asset.sha256())) { continue; }
                        String path = "s3:" + asset.objectKey();
                        if (!storage.exists(path)) { continue; }
                        boolean image = asset.contentType().startsWith("image/");
                        boolean representative = image && !represented;
                        Attachment attachment = Attachment.builder().uploader(author)
                                .fileCategory(image ? FileCategory.IMAGE : FileCategory.ATTACHMENT)
                                .originalName(asset.originalName()).storedName(asset.sha256() + "." + asset.extension())
                                .storagePath(path).contentType(asset.contentType()).fileSize(asset.size())
                                .extension(asset.extension()).checksum(asset.sha256()).build();
                        attachment.activate(AttachmentTargetType.INFO_ARTICLE, article.getId(), order++, representative);
                        attachment = attachments.save(attachment);
                        String url = "/media/attachments/" + attachment.getId() + "/download";
                        if (!body.contains("\n\n[첨부 자료]\n")) { body += "\n\n[첨부 자료]\n"; }
                        body += image ? "\n![공식 자료 이미지](" + url + ")\n" : "\n- [논문 PDF 다운로드](" + url + ") · [재배포 라이선스](" + asset.license().replace("http://", "https://") + ")\n";
                        if (representative) { thumbnail = url; represented = true; }
                        added++;
                    }
                    if (added > 0) {
                        article.attachCollectedMedia(body, thumbnail);
                        archive.saveInfoArticleSnapshot(article);
                        count += added;
                    }
                }
            }
            if (count > 0) { log.info("Attached {} collected media objects to information articles", count); }
            return count;
        } catch (java.io.IOException exception) {
            log.warn("Cannot read collected media manifest: {}", exception.getClass().getSimpleName());
            return 0;
        }
    }

    private boolean matches(InfoArticle article, Item item) {
        if (item.articleId() != null) {
            return item.articleId().equals(article.getId()) && article.getTitle().equals(item.articleTitle())
                    && item.sourceUrl() != null && item.sourceUrl().startsWith("https://")
                    && java.util.regex.Pattern.compile("(?<![\\w/])" + java.util.regex.Pattern.quote(item.sourceUrl())
                            + "(?=[\\s)<>\"]|$)").matcher(article.getContent()).find();
        }
        if (item.paperTitle() != null) {
            return item.paperTitle().equalsIgnoreCase(article.getTitle())
                    && java.util.Objects.equals(item.publicationYear(), article.getPublicationYear())
                    && (item.labName() + " · " + item.publicationYear()).equals(article.getMeta())
                    && item.sourceUrl() != null && item.sourceUrl().startsWith("https://")
                    && java.util.regex.Pattern.compile("(?<![\\w/])" + java.util.regex.Pattern.quote(item.sourceUrl())
                            + "(?=[\\s)<>\"]|$)").matcher(article.getContent()).find();
        }
        return item.sourceUrl() != null && item.sourceUrl().matches(
                "https://csai\\.jbnu\\.ac\\.kr/bbs/csai/\\d+/\\d+/artclView\\.do")
                && article.getPublicationYear() == null && article.getContent().contains(item.sourceUrl());
    }

    private boolean valid(Asset a) {
        return a != null && a.extension() != null && a.sha256() != null && a.sha256().matches("[a-f0-9]{64}")
                && TYPES.containsKey(a.extension()) && TYPES.get(a.extension()).equals(a.contentType())
                && ("objects/" + a.sha256().substring(0, 2) + "/" + a.sha256() + "." + a.extension()).equals(a.objectKey())
                && a.size() > 0 && a.size() <= 30_000_000
                && a.originalName() != null && a.originalName().length() <= 255
                && !a.originalName().contains("/") && !a.originalName().contains("\\")
                && a.originalName().chars().noneMatch(Character::isISOControl)
                && (!"pdf".equals(a.extension()) || a.redistributionAllowed() && a.license() != null
                        && a.license().matches("https?://creativecommons\\.org/(licenses/(by|by-sa)/[0-9.]+|publicdomain/zero/[0-9.]+)/?"));
    }

    public record Manifest(List<Item> items) {}
    public record Item(String sourceUrl, String paperTitle, Integer publicationYear, String labName, List<Asset> assets, Long articleId, String articleTitle) {}
    public record Asset(String objectKey, String sha256, String extension, String contentType, long size,
            String originalName, boolean redistributionAllowed, String license) {}
}
