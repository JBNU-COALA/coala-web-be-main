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
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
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
    private static final Map<String, String> NEWS_BOARD_TAGS = Map.of(
            "4927", "학과소식",
            "4928", "일반공지",
            "4929", "학사공지",
            "5849", "교류수학",
            "5289", "사업단공지",
            "4930", "취업정보");
    private static final Pattern NEWS_SOURCE_URL = Pattern.compile(
            "^https://csai\\.jbnu\\.ac\\.kr/bbs/csai/(4927|4928|4929|5849|5289|4930)/(\\d+)/artclView\\.do$");
    private static final Pattern NEWS_BACKFILL_FILE = Pattern.compile(
            "^backfill-news-(\\d{4}-\\d{2}-\\d{2})-(\\d{4}-\\d{2}-\\d{2})\\.json$");
    private static final Pattern INTERNAL_PROCESS_TEXT = Pattern.compile(
            "(?i)(SSL|timeout|타임아웃|접근.{0,12}실패|확인.{0,12}불가능|상세 정보 없음|"
                    + "확인된.{0,12}없음|재접속|web_extract|thumbnail|imageUrl|본문 이미지로 사용|"
                    + "HTTPS URL이 아니|추출.{0,8}실패)");
    private static final Pattern IMAGE_ONLY_TEXT = Pattern.compile(
            "(포스터|공지 이미지|이미지).{0,12}(참조|확인)");
    static final String UNIVERSITY_LOGO_URL = "/api/brand/jbnu.svg";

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

    @Transactional(readOnly = true)
    public void exportPublishedIndex() {
        Pattern link = Pattern.compile("https://[^\\s)<>\\\"]+");
        List<Map<String, Object>> articles = infoArticleRepository.findAllByOrderBySourceDateDescIdDesc()
                .stream().map(article -> {
                    Map<String, Object> item = new LinkedHashMap<>();
                    item.put("id", article.getId());
                    item.put("title", article.getTitle());
                    item.put("tag", article.getTag());
                    item.put("category", article.getCategory().name().toLowerCase(Locale.ROOT));
                    item.put("automated", article.getAuthor() != null && KoraAccountService.KORA_EMAIL.equals(article.getAuthor().getEmail()));
                    item.put("sourceDate", article.getSourceDate().toString());
                    item.put("imageUrl", article.getImageUrl());
                    var originalSource = Pattern.compile("\\[공식 원문 보기\\]\\((https://[^\\s)<>]+)\\)")
                            .matcher(article.getContent() == null ? "" : article.getContent());
                    item.put("sourceUrl", originalSource.find() ? originalSource.group(1) : null);
                    item.put("urls", link.matcher(article.getContent() == null ? "" : article.getContent())
                            .results().map(java.util.regex.MatchResult::group).distinct().toList());
                    return item;
                }).toList();
        try {
            writeAtomically(discoveryDirectory.resolve("published-index.json"), objectMapper.writeValueAsString(
                    Map.of("generatedAt", OffsetDateTime.now().toString(), "articles", articles)));
        } catch (IOException exception) {
            log.warn("Failed to export published discovery index", exception);
        }
    }

    @Transactional
    public int importLatestDiscoveries() {
        User author = koraAccountService.getOrCreate();
        Set<String> knownLabs = userRepository.findDistinctLabNames().stream()
                .filter(StringUtils::hasText)
                .map(String::trim)
                .collect(Collectors.toUnmodifiableSet());
        int imported = 0;
        DepartmentNoticeInventoryData noticeInventory = loadDepartmentNoticeInventory();
        imported += importDocument(discoveryDirectory.resolve("latest-contests.json"), knownLabs, author, noticeInventory);
        imported += importDocument(discoveryDirectory.resolve("latest-lab-updates.json"), knownLabs, author, noticeInventory);
        imported += importDocument(discoveryDirectory.resolve("latest-resources.json"), knownLabs, author, noticeInventory);
        imported += importDocument(
                discoveryDirectory.resolve("latest-department-notices.json"), knownLabs, author, noticeInventory);
        for (Path backfill : backfillDocuments()) {
            imported += importDocument(backfill, knownLabs, author, noticeInventory);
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

    private int importDocument(
            Path path,
            Set<String> knownLabs,
            User author,
            DepartmentNoticeInventoryData noticeInventory
    ) {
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
            if (isDepartmentNoticeBackfill(path)) {
                try {
                    validateDepartmentNoticeBatch(path, document, noticeInventory, knownLabs);
                } catch (RuntimeException exception) {
                    log.warn("Rejected complete department notice batch {}: {}", path.getFileName(), exception.getMessage());
                    return 0;
                }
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
        ValidatedCandidate validated = validateCandidate(candidate, knownLabs, backfill);
        if (validated == null || infoArticleRepository.existsByContentOrImageReference(validated.sourceUrl())) {
            return false;
        }

        InfoArticle saved = infoArticleRepository.save(InfoArticle.builder()
                .category(validated.category())
                .tag(validated.tag())
                .title(validated.title())
                .meta(validated.meta())
                .sourceName("코라")
                .sourceDate(validated.sourceDate())
                .author(author)
                .content(validated.content())
                .imageUrl(validated.imageUrl())
                .build());
        markdownArchiveService.saveInfoArticleSnapshot(saved);
        log.info("Imported discovered info article: category={}, id={}, source={}",
                validated.category(), saved.getId(), validated.sourceUrl());
        return true;
    }

    private ValidatedCandidate validateCandidate(
            DiscoveredInfoArticle candidate,
            Set<String> knownLabs,
            boolean backfill
    ) {
        if (candidate == null) {
            throw new IllegalArgumentException("article must not be null");
        }
        InfoCategory category = parseAllowedCategory(candidate.filter());
        String sourceUrl = requireHttpsUrl(candidate.sourceUrl());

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
                return null;
            }
        }

        String tag = normalizedTag(category, candidate.tag());
        String labName = category == InfoCategory.LAB
                ? requireKnownLab(candidate.labName(), knownLabs)
                : "";
        String title = requireLength(candidate.title(), "title", 150);
        String meta = requireLength(candidate.meta(), "meta", 100);
        String body = requireLength(candidate.content(), "content", 11500);
        if (category == InfoCategory.NEWS) {
            validateDepartmentNoticeMetadata(candidate, sourceUrl, sourceDate, tag, meta);
        }
        String verifiedImageUrl = optionalVerifiedImageUrl(candidate.imageUrl(), sourceUrl, category);
        validateArticleFormat(category, body, verifiedImageUrl);
        String imageUrl = imageUrlWithOfficialFallback(verifiedImageUrl, sourceUrl);
        String content = buildContent(category, labName, body, sourceUrl, imageUrl);
        contentSafetyService.validateMarkdown(title);
        contentSafetyService.validateMarkdown(meta);
        contentSafetyService.validateMarkdown(content);

        return new ValidatedCandidate(category, tag, title, meta, sourceDate, sourceUrl, imageUrl, content);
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

    private String optionalVerifiedImageUrl(String value, String sourceUrl, InfoCategory category) {
        if (!StringUtils.hasText(value)) {
            return "";
        }
        String imageUrl = requireLength(value, "imageUrl", 500);
        URI image = URI.create(imageUrl);
        URI source = URI.create(sourceUrl);
        // Legacy department pages embed HTTP editor media. Omit that optional image;
        // never fetch it or invent an HTTPS replacement for an unverified resource.
        if (category == InfoCategory.NEWS && NEWS_SOURCE_URL.matcher(sourceUrl).matches()
                && "http".equalsIgnoreCase(image.getScheme())
                && "csai.jbnu.ac.kr".equalsIgnoreCase(image.getHost())
                && image.getUserInfo() == null && (image.getPort() == -1 || image.getPort() == 80)
                && image.getRawQuery() == null && image.getRawFragment() == null
                && image.normalize().getPath().startsWith("/CrossEditor/")) {
            return "";
        }
        if (!"https".equalsIgnoreCase(image.getScheme()) || !StringUtils.hasText(image.getHost())
                || image.getUserInfo() != null || isUnsafeHost(image.getHost())
                || !hostsAreRelated(source.getHost(), image.getHost())) {
            throw new IllegalArgumentException("imageUrl must be official HTTPS media related to sourceUrl");
        }
        return image.normalize().toString();
    }

    private String imageUrlWithOfficialFallback(String verifiedImageUrl, String sourceUrl) {
        if (StringUtils.hasText(verifiedImageUrl)) {
            return verifiedImageUrl.equals("https://csai.jbnu.ac.kr/sites/csai/images/logo.png") || verifiedImageUrl.equals("https://www.jbnu.ac.kr/resources/user/web/img/icon/icon_logo_blue.svg")
                    ? UNIVERSITY_LOGO_URL : verifiedImageUrl;
        }
        URI source = URI.create(sourceUrl);
        String host = source.getHost().toLowerCase(Locale.ROOT);
        if (host.equals("csai.jbnu.ac.kr") && source.getPath().startsWith("/bbs/csai/")) {
            return UNIVERSITY_LOGO_URL;
        }
        if (host.equals("jbnu.ac.kr") || host.endsWith(".jbnu.ac.kr")) {
            return UNIVERSITY_LOGO_URL;
        }
        return "";
    }

    private DepartmentNoticeInventoryData loadDepartmentNoticeInventory() {
        Path path = discoveryDirectory.resolve("department-notice-inventory.json");
        if (!Files.isRegularFile(path)) {
            return DepartmentNoticeInventoryData.empty();
        }
        try {
            DepartmentNoticeInventory inventory = objectMapper.readValue(
                    path.toFile(), DepartmentNoticeInventory.class);
            if (inventory.notices() == null) {
                return DepartmentNoticeInventoryData.empty();
            }
            LocalDate startDate = LocalDate.parse(inventory.startDate());
            LocalDate endDate = LocalDate.parse(inventory.endDate());
            if (startDate.isAfter(endDate)) {
                throw new IllegalArgumentException("inventory date window is reversed");
            }
            Map<String, DepartmentNoticeTarget> bySource = new LinkedHashMap<>();
            for (DepartmentNoticeTarget notice : inventory.notices()) {
                if (notice == null || !StringUtils.hasText(notice.sourceUrl())
                        || bySource.putIfAbsent(notice.sourceUrl(), notice) != null) {
                    throw new IllegalArgumentException("inventory contains a null or duplicate sourceUrl");
                }
            }
            return new DepartmentNoticeInventoryData(startDate, endDate, Map.copyOf(bySource));
        } catch (IOException | RuntimeException exception) {
            log.warn("Failed to load strict department notice inventory: {}", exception.getMessage());
            return DepartmentNoticeInventoryData.empty();
        }
    }

    private boolean isDepartmentNoticeBackfill(Path path) {
        return NEWS_BACKFILL_FILE.matcher(path.getFileName().toString()).matches();
    }

    private void validateDepartmentNoticeBatch(
            Path path,
            DiscoveredInfoDocument document,
            DepartmentNoticeInventoryData inventory,
            Set<String> knownLabs
    ) {
        if (!document.isBackfill()) {
            throw new IllegalArgumentException("news backfill document must set backfill=true");
        }
        if (inventory.notices().isEmpty()) {
            throw new IllegalArgumentException("authoritative department notice inventory is missing or invalid");
        }
        Matcher fileName = NEWS_BACKFILL_FILE.matcher(path.getFileName().toString());
        if (!fileName.matches()) {
            throw new IllegalArgumentException("invalid news backfill filename");
        }
        LocalDate startDate = LocalDate.parse(fileName.group(1));
        LocalDate endDate = LocalDate.parse(fileName.group(2));
        if (startDate.isAfter(endDate)) {
            throw new IllegalArgumentException("news backfill date window is reversed");
        }
        if (startDate.isBefore(inventory.startDate()) || endDate.isAfter(inventory.endDate())) {
            throw new IllegalArgumentException("news backfill date window is not covered by the inventory");
        }

        Map<String, DepartmentNoticeTarget> expected = inventory.notices().values().stream()
                .filter(notice -> {
                    LocalDate sourceDate = LocalDate.parse(notice.sourceDate());
                    return !sourceDate.isBefore(startDate) && !sourceDate.isAfter(endDate);
                })
                .collect(Collectors.toMap(
                        DepartmentNoticeTarget::sourceUrl,
                        notice -> notice,
                        (first, second) -> {
                            throw new IllegalArgumentException("duplicate sourceUrl in inventory date window");
                        },
                        LinkedHashMap::new));

        Set<String> actualUrls = new HashSet<>();
        for (DiscoveredInfoArticle candidate : document.articles()) {
            if (candidate == null || !actualUrls.add(candidate.sourceUrl())) {
                throw new IllegalArgumentException("news backfill contains a null or duplicate article");
            }
        }
        if (!actualUrls.equals(expected.keySet())) {
            Set<String> missing = new HashSet<>(expected.keySet());
            missing.removeAll(actualUrls);
            Set<String> unexpected = new HashSet<>(actualUrls);
            unexpected.removeAll(expected.keySet());
            throw new IllegalArgumentException(
                    "batch inventory mismatch: expected=" + expected.size()
                            + ", actual=" + actualUrls.size()
                            + ", missing=" + missing.size()
                            + ", unexpected=" + unexpected.size());
        }

        for (DiscoveredInfoArticle candidate : document.articles()) {
            DepartmentNoticeTarget target = expected.get(candidate.sourceUrl());
            if (!target.tag().equals(candidate.tag())
                    || !target.title().equals(candidate.title())
                    || !target.sourceDate().equals(candidate.sourceDate())) {
                throw new IllegalArgumentException("article metadata differs from authoritative inventory");
            }
            validateCandidate(candidate, knownLabs, true);
        }
    }

    private void validateDepartmentNoticeMetadata(
            DiscoveredInfoArticle candidate,
            String sourceUrl,
            LocalDate sourceDate,
            String tag,
            String meta
    ) {
        Matcher source = NEWS_SOURCE_URL.matcher(sourceUrl);
        if (!source.matches()) {
            throw new IllegalArgumentException("news sourceUrl must be a canonical CSAI board detail URL");
        }
        if (!NEWS_BOARD_TAGS.get(source.group(1)).equals(tag)) {
            throw new IllegalArgumentException("news tag does not match its official board");
        }
        String expectedMeta = "전북대학교 컴퓨터인공지능학부 · " + sourceDate;
        if (!expectedMeta.equals(meta)) {
            throw new IllegalArgumentException("news meta must contain the exact official sourceDate");
        }
        if (StringUtils.hasText(candidate.deadline()) || StringUtils.hasText(candidate.labName())) {
            throw new IllegalArgumentException("news deadline and labName must be null");
        }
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

    private void validateArticleFormat(InfoCategory category, String body, String verifiedImageUrl) {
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
        List<String> lines = body.lines().map(String::strip).filter(StringUtils::hasText).toList();
        int headingIndex = 0;
        int bulletsInSection = 0;
        int bulletCount = 0;
        Set<String> uniqueBullets = new HashSet<>();
        for (String line : lines) {
            if (headingIndex < requiredHeadings.size() && line.equals(requiredHeadings.get(headingIndex))) {
                if (headingIndex > 0 && bulletsInSection == 0) {
                    throw new IllegalArgumentException("each content section must contain at least one bullet");
                }
                headingIndex++;
                bulletsInSection = 0;
                continue;
            }
            if (requiredHeadings.contains(line) || line.matches("^\\[[^]]+]$")) {
                throw new IllegalArgumentException("content headings must appear exactly once in the required order");
            }
            if (headingIndex == 0 || !line.startsWith("- ") || line.length() <= 2) {
                throw new IllegalArgumentException("content may contain only bullet lines under required headings");
            }
            if (line.length() > 700) {
                throw new IllegalArgumentException("content bullet exceeds 700 characters");
            }
            String normalizedBullet = line.substring(2).replaceAll("\\s+", " ").trim();
            if (!uniqueBullets.add(normalizedBullet)) {
                throw new IllegalArgumentException("content contains a duplicate bullet");
            }
            bulletCount++;
            bulletsInSection++;
        }
        if (headingIndex != requiredHeadings.size() || bulletsInSection == 0) {
            throw new IllegalArgumentException("content must contain every required heading with bullets");
        }
        if (bulletCount > 32) {
            throw new IllegalArgumentException("content exceeds the 32-bullet review limit");
        }
        if (body.contains("![") || body.contains("[출처]") || body.matches("(?s).*</?[A-Za-z][^>]*>.*")) {
            throw new IllegalArgumentException("content must not contain images, source sections, or HTML");
        }
        if (category == InfoCategory.NEWS) {
            if (body.length() < 120) {
                throw new IllegalArgumentException("news content is too sparse for publication");
            }
            if (INTERNAL_PROCESS_TEXT.matcher(body).find()) {
                throw new IllegalArgumentException("news content contains extraction or internal process commentary");
            }
            if (body.lines().map(String::strip).anyMatch(line -> line.equals("- 첨부파일 없음")
                    || line.equals("- 원문 확인") || line.equals("- 공식 원문 확인"))) {
                throw new IllegalArgumentException("news content contains a non-substantive filler bullet");
            }
            if (IMAGE_ONLY_TEXT.matcher(body).find() && !StringUtils.hasText(verifiedImageUrl)) {
                throw new IllegalArgumentException("news refers readers to an image but has no verified content image");
            }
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

    private record DepartmentNoticeInventory(
            String generatedAt,
            String startDate,
            String endDate,
            List<DepartmentNoticeTarget> notices
    ) {
    }

    private record DepartmentNoticeTarget(String tag, String title, String sourceDate, String sourceUrl) {
    }

    private record DepartmentNoticeInventoryData(
            LocalDate startDate,
            LocalDate endDate,
            Map<String, DepartmentNoticeTarget> notices
    ) {
        private static DepartmentNoticeInventoryData empty() {
            return new DepartmentNoticeInventoryData(null, null, Map.of());
        }
    }

    private record ValidatedCandidate(
            InfoCategory category,
            String tag,
            String title,
            String meta,
            LocalDate sourceDate,
            String sourceUrl,
            String imageUrl,
            String content
    ) {
    }
}
