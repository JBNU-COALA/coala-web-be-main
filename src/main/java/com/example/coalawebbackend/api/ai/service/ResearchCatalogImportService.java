package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Imports only operator-validated catalogues promoted out of Hermes staging. */
@Slf4j
@Service
public class ResearchCatalogImportService {
    private final InfoArticleRepository articles;
    private final UserRepository users;
    private final KoraAccountService kora;
    private final ContentSafetyService safety;
    private final MarkdownArchiveService archive;
    private final Path directory;
    private final ObjectMapper mapper = new ObjectMapper()
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);

    public ResearchCatalogImportService(InfoArticleRepository articles, UserRepository users,
            KoraAccountService kora, ContentSafetyService safety, MarkdownArchiveService archive,
            @Value("${app.ai.discovery.directory}") String directory) {
        this.articles = articles;
        this.users = users;
        this.kora = kora;
        this.safety = safety;
        this.archive = archive;
        this.directory = Path.of(directory).resolve("research");
    }

    @Transactional
    public int importCatalogues() {
        if (!Files.isDirectory(directory)) { return 0; }
        Set<String> knownLabs = new HashSet<>(users.findDistinctLabNames());
        knownLabs.addAll(approvedLabs());
        List<Prepared> prepared = new ArrayList<>();
        try (var files = Files.list(directory)) {
            for (Path path : files.filter(p -> p.getFileName().toString().endsWith(".json")).sorted().toList()) {
                try {
                    if (!Files.isRegularFile(path) || Files.size(path) > 2_000_000) {
                        throw new IllegalArgumentException("Invalid catalogue size");
                    }
                    Catalog catalog = mapper.readValue(path.toFile(), Catalog.class);
                    if (!knownLabs.contains(catalog.labName()) || catalog.papers() == null
                            || catalog.papers().size() > 1000 || catalog.sources() == null) {
                        throw new IllegalArgumentException("Unknown lab or invalid paper list");
                    }
                    // Validate a whole file before adding any of its rows.
                    List<Prepared> batch = new ArrayList<>();
                    for (Paper paper : catalog.papers()) { batch.add(prepare(catalog, paper)); }
                    prepared.addAll(batch);
                } catch (Exception exception) {
                    log.warn("Rejected research catalogue {}: {}", path.getFileName(), exception.getClass().getSimpleName());
                }
            }
        } catch (java.io.IOException exception) {
            log.warn("Cannot list research catalogues");
            return 0;
        }
        int imported = 0;
        int enriched = 0;
        var authors = new java.util.HashMap<String, java.util.Set<String>>();
        for (Prepared row : prepared) {
            authors.computeIfAbsent(row.key(), key -> new java.util.HashSet<>()).add(authorLine(row.content()));
        }
        for (Prepared row : prepared) {
            String authorLine = authorLine(row.content());
            boolean distinctAuthors = authors.get(row.key()).size() > 1;
            String key = distinctAuthors ? authorKey(row.key(), authorLine) : row.key();
            InfoArticle existing = articles.findByPublicationKey(key).orElse(null);
            if (existing == null) {
                var candidates = articles.findAllByPublicationYearAndTitleIgnoreCaseAndMeta(row.year(), row.title(), row.meta());
                existing = candidates.stream().filter(a -> (!distinctAuthors && candidates.size() == 1)
                        || a.getContent().lines().anyMatch(authorLine::equals)).findFirst().orElse(null);
            }
            if (existing == null) {
                String labPrefix = row.meta().substring(0, row.meta().lastIndexOf(" · ")) + " · ";
                if (!authorLine.endsWith("원문 서지정보 참조")) {
                    var revisions = articles.findByTitleIgnoreCaseAndPublicationYearIsNotNull(row.title()).stream()
                            .filter(a -> a.getMeta().startsWith(labPrefix)
                                    && a.getContent().lines().anyMatch(authorLine::equals)
                                    && (a.getContent().contains("[출처]\n" + row.source() + "\n")
                                    || a.getContent().endsWith("[출처]\n" + row.source())))
                            .toList();
                    if (revisions.size() == 1) { existing = articles.findForUpdate(revisions.getFirst().getId()).orElse(null); }
                }
            }
            if (existing != null) {
                String content = row.content();
                int media = existing.getContent().indexOf("\n\n[첨부 자료]\n");
                if (media >= 0) { content += existing.getContent().substring(media); }
                if (existing.isPublicationManaged() && (!templateText(existing.getContent()).equals(templateText(content)) || !java.util.Objects.equals(existing.getPublicationYear(), row.year()))) {
                    existing.enrichResearchContent(content, key);
                    existing.reviseResearchYear(row.year(), row.meta());
                    archive.saveInfoArticleSnapshot(existing);
                    enriched++;
                }
                continue;
            }
            InfoArticle article = articles.save(InfoArticle.builder()
                    .category(InfoCategory.LAB).tag("논문").title(row.title()).meta(row.meta())
                    .sourceName("코라").author(kora.getOrCreate()).publicationKey(key)
                    .publicationManaged(true)
                    .publicationYear(row.year()).sourceDate(LocalDate.of(row.year(), 1, 1))
                    .content(row.content()).imageUrl(InfoDiscoveryImportService.UNIVERSITY_LOGO_URL).build());
            archive.saveInfoArticleSnapshot(article);
            imported++;
        }
        if (imported > 0) { log.info("Imported {} verified research papers", imported); }
        if (enriched > 0) { log.info("Enriched {} managed research papers", enriched); }
        return imported;
    }

    private String authorLine(String content) {
        return content.lines().filter(line -> line.startsWith("- 저자: ")).findFirst().orElse("");
    }

    private String authorKey(String key, String authors) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest((key + "|" + authors).getBytes(StandardCharsets.UTF_8)));
        } catch (java.security.NoSuchAlgorithmException exception) {
            throw new IllegalStateException(exception);
        }
    }

    /**
     * Labs whose official publication roots were approved in research-sources.json.
     * A lab stays importable even before any member has entered it in a profile.
     */
    private Set<String> approvedLabs() {
        Path sources = directory.resolveSibling("research-sources.json");
        try {
            if (!Files.isRegularFile(sources) || Files.size(sources) > 200_000) { return Set.of(); }
            Set<String> labs = new HashSet<>();
            var fields = mapper.readTree(sources.toFile()).fields();
            while (fields.hasNext()) {
                var entry = fields.next();
                String lab = entry.getKey().strip();
                if (!lab.isEmpty() && lab.length() <= 90 && entry.getValue().isArray() && !entry.getValue().isEmpty()) {
                    labs.add(lab);
                }
            }
            return labs;
        } catch (Exception exception) {
            log.warn("Cannot read approved research sources: {}", exception.getClass().getSimpleName());
            return Set.of();
        }
    }

    private String templateText(String content) {
        // A new writing template alone must not silently rewrite an existing publication.
        return content.replace("연구실/교수 공개 논문 목록에 등재된 자료입니다. 과거 논문의 당시 전북대 소속을 의미하지 않습니다.",
                        "연구실·교수의 공개 논문 목록에서 확인할 수 있습니다.")
                .replace("소속 근거: ", "논문 목록: ").replace("년 (월·일을 추정하지 않음)", "년");
    }

    private Prepared prepare(Catalog catalog, Paper paper) throws Exception {
        String title = text(paper.title(), 500);
        if (paper.year() == null || paper.year() < 1900 || paper.year() > LocalDate.now().getYear() + 1) {
            throw new IllegalArgumentException("Invalid publication year");
        }
        String source = https(paper.sourceUrl());
        String evidence = https(paper.affiliationEvidenceUrl());
        if (!catalog.sources().contains(evidence)) { throw new IllegalArgumentException("Missing affiliation evidence"); }
        String summary = text(paper.summary(), 5000);
        String doi = paper.doi() == null ? "" : paper.doi().trim().toLowerCase(Locale.ROOT);
        if (!doi.isEmpty() && !doi.matches("10\\.\\d{4,9}/[^\\s<>]+")) {
            throw new IllegalArgumentException("Invalid DOI");
        }
        // A DOI may be discovered on a later pass; enriching metadata must not create a second paper.
        String identity = java.text.Normalizer.normalize(title, java.text.Normalizer.Form.NFKC)
                .toLowerCase(Locale.ROOT).replaceAll("[^\\p{L}\\p{N}]", "") + "|" + paper.year();
        String key = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                .digest((catalog.labName() + "|" + identity).getBytes(StandardCharsets.UTF_8)));
        String venue = paper.venue() == null || paper.venue().isBlank() ? "발표처 미확인" : text(paper.venue(), 500);
        String authors = paper.authors() == null || paper.authors().isEmpty() ? "원문 서지정보 참조"
                : text(String.join(", ", paper.authors()), 4000);
        String body = "[핵심 요약]\n- " + summary.replace("\n", " ")
                + "\n\n[연구 내용]\n- 원문 제목: " + title + "\n- 저자: " + authors
                + "\n\n[연구실 연관성]\n- 연구실·교수의 공개 논문 목록에서 확인할 수 있습니다."
                + "\n- 논문 목록: " + evidence
                + "\n\n[발표 정보]\n- 발표 연도: " + paper.year() + "년"
                + "\n- 발표처: " + venue + (doi.isEmpty() ? "" : "\n- DOI: " + doi)
                + "\n\n[연구실]\n" + catalog.labName() + "\n\n[출처]\n" + source;
        if (paper.openAccessUrl() != null && !paper.openAccessUrl().isBlank()) {
            body += "\n\n[공개 원문]\n" + https(paper.openAccessUrl());
        }
        safety.validateMarkdown(title);
        safety.validateMarkdown(body);
        String meta = catalog.labName() + " · " + paper.year();
        if (meta.length() > 100) { throw new IllegalArgumentException("Lab metadata too long"); }
        return new Prepared(key, title, meta, paper.year(), body, source);
    }

    private String text(String value, int maximum) {
        if (value == null || value.isBlank() || value.length() > maximum) {
            throw new IllegalArgumentException("Invalid text field");
        }
        return value.strip();
    }

    private String https(String value) {
        URI uri = URI.create(text(value, 1000));
        if (!"https".equals(uri.getScheme()) || uri.getHost() == null || uri.getUserInfo() != null
                || uri.getPort() != -1 || uri.getHost().equals("localhost") || !uri.getHost().contains(".")) {
            throw new IllegalArgumentException("Expected public HTTPS evidence URL");
        }
        return uri.toString();
    }

    public record Catalog(String labName, List<String> sources, List<Paper> papers) {}
    public record Paper(String title, List<String> authors, Integer year, String venue, String doi,
            String sourceUrl, String affiliationEvidenceUrl, String summary, String openAccessUrl, String license) {}
    private record Prepared(String key, String title, String meta, int year, String content, String source) {}
}
