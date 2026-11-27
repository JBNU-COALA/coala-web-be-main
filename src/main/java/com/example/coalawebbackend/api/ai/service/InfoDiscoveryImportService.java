package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.ai.dto.DiscoveredInfoArticle;
import com.example.coalawebbackend.api.ai.dto.DiscoveredInfoDocument;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.entity.InfoCategory;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.net.InetAddress;
import java.net.URI;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.nio.file.AtomicMoveNotSupportedException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.nio.file.attribute.PosixFilePermissions;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

@Slf4j
@Service
public class InfoDiscoveryImportService {

    private static final long MAX_DISCOVERY_FILE_SIZE = 2 * 1024 * 1024;
    private static final Set<String> LAB_TAGS = Set.of("연구실", "논문", "연구소식");
    private static final Set<String> RESOURCE_TAGS = Set.of("개발자료", "교육", "행사", "장학", "취업");
    private static final Set<String> NEWS_TAGS = Set.of(
            "학과소식", "일반공지", "학사공지", "교류수학", "사업단공지", "취업정보");

    private final ObjectMapper objectMapper = new ObjectMapper().findAndRegisterModules();
    private final InfoArticleRepository infoArticleRepository;
    private final UserRepository userRepository;
    private final KoraAccountService koraAccountService;
    private final ContentSafetyService contentSafetyService;
    private final MarkdownArchiveService markdownArchiveService;
    private final Path discoveryDirectory;

    public InfoDiscoveryImportService(
            InfoArticleRepository infoArticleRepository,
            UserRepository userRepository,
            KoraAccountService koraAccountService,
            ContentSafetyService contentSafetyService,
            MarkdownArchiveService markdownArchiveService,
            @Value("${app.ai.discovery.directory}") String discoveryDirectory
    ) {
        this.infoArticleRepository = infoArticleRepository;
        this.userRepository = userRepository;
        this.koraAccountService = koraAccountService;
        this.contentSafetyService = contentSafetyService;
        this.markdownArchiveService = markdownArchiveService;
        this.discoveryDirectory = Path.of(discoveryDirectory).toAbsolutePath().normalize();
    }

    public void exportLabTargets() {
        List<String> labs = userRepository.findDistinctLabNames().stream()
                .filter(StringUtils::hasText)
                .map(String::trim)
                .distinct()
                .sorted()
                .toList();
        Map<String, Object> document = new LinkedHashMap<>();
        document.put("generatedAt", OffsetDateTime.now().toString());
        document.put("department", "전북대학교 컴퓨터인공지능학부");
        document.put("labs", labs);
        try {
            writeAtomically(discoveryDirectory.resolve("lab-targets.json"), objectMapper.writeValueAsString(document));
            log.info("Exported {} lab discovery targets", labs.size());
        } catch (IOException exception) {
            log.warn("Failed to export lab discovery targets", exception);
        }
    }

    public void ensureKoraAccount() {
        koraAccountService.getOrCreate();
    }

    @Transactional
    public int importLatestDiscoveries() {
        User author = koraAccountService.getOrCreate();
        Set<String> knownLabs = userRepository.findDistinctLabNames().stream()
                .filter(StringUtils::hasText)
                .map(String::trim)
                .collect(Collectors.toUnmodifiableSet());
        int imported = 0;
        imported += importDocument(discoveryDirectory.resolve("latest-contests.json"), knownLabs, author);
        imported += importDocument(discoveryDirectory.resolve("latest-lab-updates.json"), knownLabs, author);
        imported += importDocument(discoveryDirectory.resolve("latest-resources.json"), knownLabs, author);
        imported += importDocument(discoveryDirectory.resolve("latest-department-notices.json"), knownLabs, author);
        for (Path backfill : backfillDocuments()) {
            imported += importDocument(backfill, knownLabs, author);
        }
        return imported;
    }

    private List<Path> backfillDocuments() {
        if (!Files.isDirectory(discoveryDirectory)) {
            return List.of();
        }
        try (Stream<Path> files = Files.list(discoveryDirectory)) {
            return files
                    .filter(Files::isRegularFile)
                    .filter(path -> path.getFileName().toString().startsWith("backfill-"))
                    .filter(path -> path.getFileName().toString().endsWith(".json"))
                    .sorted()
                    .toList();
        } catch (IOException exception) {
            log.warn("Failed to list discovery backfill documents", exception);
            return List.of();
        }
    }

    private int importDocument(Path path, Set<String> knownLabs, User author) {
        if (!Files.isRegularFile(path)) {
            return 0;
        }
        try {
            long size = Files.size(path);
            if (size <= 0 || size > MAX_DISCOVERY_FILE_SIZE) {
                log.warn("Skipping discovery file with invalid size: path={}, size={}", path, size);
                return 0;
            }
            DiscoveredInfoDocument document = objectMapper.readValue(path.toFile(), DiscoveredInfoDocument.class);
            if (document.articles() == null) {
                return 0;
            }
            int imported = 0;
            for (DiscoveredInfoArticle candidate : document.articles()) {
                try {
                    if (importCandidate(candidate, knownLabs, author, document.isBackfill())) {
                        imported++;
                    }
                } catch (RuntimeException exception) {
                    log.warn("Skipped invalid discovered article from {}: {}", path.getFileName(), exception.getMessage());
                }
            }
            return imported;
        } catch (IOException exception) {
            log.warn("Failed to read discovery file: {}", path, exception);
            return 0;
        }
    }

    private boolean importCandidate(
            DiscoveredInfoArticle candidate,
            Set<String> knownLabs,
            User author,
            boolean backfill
    ) {
        if (candidate == null) {
            return false;
        }
        InfoCategory category = parseAllowedCategory(candidate.filter());
        String sourceUrl = requireHttpsUrl(candidate.sourceUrl());
        if (infoArticleRepository.existsByContentOrImageReference(sourceUrl)) {
            return false;
        }

        LocalDate sourceDate = LocalDate.parse(requireText(candidate.sourceDate(), "sourceDate"));
        if (sourceDate.isAfter(LocalDate.now().plusDays(1))) {
            throw new IllegalArgumentException("sourceDate is in the future");
        }
        if (backfill && sourceDate.isBefore(LocalDate.now().minusMonths(3))) {
            throw new IllegalArgumentException("backfill sourceDate is outside the three-month window");
        }
        if (category == InfoCategory.CONTEST) {
            LocalDate deadline = LocalDate.parse(requireText(candidate.deadline(), "deadline"));
            if (!backfill && deadline.isBefore(LocalDate.now())) {
                return false;
            }
        }

        String tag = normalizedTag(category, candidate.tag());
        String labName = category == InfoCategory.LAB
                ? requireKnownLab(candidate.labName(), knownLabs)
                : "";
        String title = requireLength(candidate.title(), "title", 150);
        String meta = requireLength(candidate.meta(), "meta", 100);
        String body = requireLength(candidate.content(), "content", 11500);
        validateArticleFormat(category, body);
        String imageUrl = optionalVerifiedImageUrl(candidate.imageUrl(), sourceUrl);
        String content = buildContent(category, labName, body, sourceUrl, imageUrl);
        contentSafetyService.validateMarkdown(title);
        contentSafetyService.validateMarkdown(meta);
        contentSafetyService.validateMarkdown(content);

        InfoArticle saved = infoArticleRepository.save(InfoArticle.builder()
                .category(category)
                .tag(tag)
                .title(title)
                .meta(meta)
                .sourceName("코라")
                .sourceDate(sourceDate)
                .author(author)
                .content(content)
                .imageUrl(imageUrl)
                .build());
        markdownArchiveService.saveInfoArticleSnapshot(saved);
        log.info("Imported discovered info article: category={}, id={}, source={}", category, saved.getId(), sourceUrl);
        return true;
    }

    private InfoCategory parseAllowedCategory(String value) {
        String normalized = requireText(value, "filter").toLowerCase(Locale.ROOT);
        return switch (normalized) {
            case "contest" -> InfoCategory.CONTEST;
            case "lab" -> InfoCategory.LAB;
            case "resource" -> InfoCategory.RESOURCE;
            case "news" -> InfoCategory.NEWS;
            default -> throw new IllegalArgumentException("unsupported discovery filter");
        };
    }

    private String normalizedTag(InfoCategory category, String value) {
        if (category == InfoCategory.CONTEST) {
            return "대회";
        }
        String tag = requireLength(value, "tag", 30);
        if (category == InfoCategory.LAB && !LAB_TAGS.contains(tag)) {
            throw new IllegalArgumentException("unsupported lab tag");
        }
        if (category == InfoCategory.RESOURCE && !RESOURCE_TAGS.contains(tag)) {
            throw new IllegalArgumentException("unsupported resource tag");
        }
        if (category == InfoCategory.NEWS && !NEWS_TAGS.contains(tag)) {
            throw new IllegalArgumentException("unsupported news tag");
        }
        return tag;
    }

    private String requireKnownLab(String value, Set<String> knownLabs) {
        String lab = requireLength(value, "labName", 150);
        if (!knownLabs.contains(lab)) {
            throw new IllegalArgumentException("labName is not present in the database");
        }
        return lab;
    }

    private String requireHttpsUrl(String value) {
        String url = requireLength(value, "sourceUrl", 1000);
        URI uri = URI.create(url);
        if (!"https".equalsIgnoreCase(uri.getScheme()) || !StringUtils.hasText(uri.getHost())
                || uri.getUserInfo() != null || isUnsafeHost(uri.getHost())) {
            throw new IllegalArgumentException("sourceUrl must be an absolute HTTPS URL");
        }
        return uri.normalize().toString();
    }

    private String optionalVerifiedImageUrl(String value, String sourceUrl) {
        if (!StringUtils.hasText(value)) {
            return "";
        }
        String imageUrl = requireLength(value, "imageUrl", 500);
        URI image = URI.create(imageUrl);
        URI source = URI.create(sourceUrl);
        if (!"https".equalsIgnoreCase(image.getScheme()) || !StringUtils.hasText(image.getHost())
                || image.getUserInfo() != null || isUnsafeHost(image.getHost())
                || !hostsAreRelated(source.getHost(), image.getHost())) {
            throw new IllegalArgumentException("imageUrl must be official HTTPS media related to sourceUrl");
        }
        return image.normalize().toString();
    }

    private boolean hostsAreRelated(String first, String second) {
        String left = first.toLowerCase(Locale.ROOT);
        String right = second.toLowerCase(Locale.ROOT);
        return left.equals(right) || left.endsWith("." + right) || right.endsWith("." + left);
    }

    private boolean isUnsafeHost(String host) {
        String normalized = host.toLowerCase(Locale.ROOT);
        if (normalized.equals("localhost") || normalized.endsWith(".localhost")
                || normalized.equals("0.0.0.0") || normalized.equals("::1")) {
            return true;
        }
        if (!normalized.matches("^[0-9a-f:.]+$")) {
            return false;
        }
        try {
            InetAddress address = InetAddress.getByName(normalized);
            return address.isAnyLocalAddress() || address.isLoopbackAddress()
                    || address.isLinkLocalAddress() || address.isSiteLocalAddress();
        } catch (UnknownHostException exception) {
            return true;
        }
    }

    private void validateArticleFormat(InfoCategory category, String body) {
        boolean containsJapaneseScript = body.codePoints().anyMatch(codePoint ->
                (codePoint >= 0x3040 && codePoint <= 0x30ff) || (codePoint >= 0x31f0 && codePoint <= 0x31ff));
        if (containsJapaneseScript) {
            throw new IllegalArgumentException("content must use Korean prose without Japanese script");
        }
        List<String> requiredHeadings = switch (category) {
            case CONTEST -> List.of("[핵심 요약]", "[지원 대상]", "[접수 일정]", "[혜택]");
            case LAB -> List.of("[핵심 요약]", "[연구 내용]", "[연구실 연관성]", "[발표 정보]");
            case RESOURCE -> List.of("[핵심 요약]", "[추천 대상]", "[활용 방법]", "[공식 정보]");
            case NEWS -> List.of("[핵심 요약]", "[주요 내용]", "[대상 및 일정]", "[확인 사항]");
        };
        int previousIndex = -1;
        for (String heading : requiredHeadings) {
            int index = body.indexOf(heading);
            if (index <= previousIndex) {
                throw new IllegalArgumentException("content must contain ordered bracket headings");
            }
            previousIndex = index;
        }
        long bulletCount = body.lines().filter(line -> line.stripLeading().startsWith("- ")).count();
        if (bulletCount < requiredHeadings.size()) {
            throw new IllegalArgumentException("content must use bullet points under bracket headings");
        }
    }

    private String requireLength(String value, String field, int maxLength) {
        String normalized = requireText(value, field);
        if (normalized.length() > maxLength) {
            throw new IllegalArgumentException(field + " exceeds " + maxLength + " characters");
        }
        return normalized;
    }

    private String requireText(String value, String field) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(field + " is required");
        }
        return value.trim();
    }

    private String buildContent(
            InfoCategory category,
            String labName,
            String body,
            String sourceUrl,
            String imageUrl
    ) {
        String image = StringUtils.hasText(imageUrl)
                ? "![관련 공식 이미지](<" + imageUrl + ">)\n\n"
                : "";
        String labHeader = category == InfoCategory.LAB ? "[연구실]\n- " + labName + "\n\n" : "";
        return image + labHeader + body + "\n\n[출처]\n- [공식 원문 보기](" + sourceUrl + ")";
    }

    private void writeAtomically(Path path, String content) throws IOException {
        if (!path.startsWith(discoveryDirectory)) {
            throw new IllegalArgumentException("Invalid discovery path");
        }
        Files.createDirectories(path.getParent());
        Path temporary = Files.createTempFile(path.getParent(), path.getFileName().toString(), ".tmp");
        Files.writeString(temporary, content, StandardCharsets.UTF_8);
        try {
            Files.setPosixFilePermissions(temporary, PosixFilePermissions.fromString("rw-r--r--"));
        } catch (UnsupportedOperationException ignored) {
            // POSIX permissions are unavailable on some test and development filesystems.
        }
        try {
            Files.move(temporary, path, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
        } catch (AtomicMoveNotSupportedException exception) {
            Files.move(temporary, path, StandardCopyOption.REPLACE_EXISTING);
        }
    }
}
