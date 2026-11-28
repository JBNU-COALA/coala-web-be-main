package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.knowledge.entity.DiscoveryKnowledge;
import com.example.coalawebbackend.domain.knowledge.repository.DiscoveryKnowledgeRepository;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.Set;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Revalidates model artifacts against local official evidence before database ingestion. */
@Slf4j
@Service
public class DiscoveryKnowledgeImportService {
    private final DiscoveryKnowledgeRepository repository;
    private final Path root;
    private final ObjectMapper mapper = new ObjectMapper();

    public DiscoveryKnowledgeImportService(DiscoveryKnowledgeRepository repository,
            @Value("${app.ai.discovery.directory}") String directory) {
        this.repository = repository; this.root = Path.of(directory);
    }

    @Transactional
    public int importKnowledge() {
        Path directory = root.resolve("knowledge");
        if (!Files.isDirectory(directory)) { return 0; }
        int count = 0;
        try (var paths = Files.list(directory)) {
            for (Path path : paths.filter(p -> p.getFileName().toString().matches("[a-f0-9]{64}\\.json"))
                    .sorted().limit(10000).toList()) {
                DiscoveryKnowledge record;
                try {
                    if (flagged(path)) {
                        repository.deleteById(path.getFileName().toString().replace(".json", ""));
                        continue;
                    }
                    record = validate(path);
                } catch (Exception e) {
                    log.debug("Skipped unverified knowledge {}: {}", path.getFileName(), e.getClass().getSimpleName());
                    continue;
                }
                var previous = repository.findById(record.getSourceKey());
                if (previous.isPresent() && previous.get().getEvidenceHash().equals(record.getEvidenceHash())
                        && previous.get().getContent().equals(record.getContent())) { continue; }
                repository.save(record); count++;
            }
        } catch (java.io.IOException e) { log.warn("Cannot list knowledge corpus"); }
        if (count > 0) { log.info("Imported {} verified Hermes knowledge records", count); }
        return count;
    }

    DiscoveryKnowledge validate(Path path) throws Exception {
        require(!flagged(path));
        JsonNode doc = read(path);
        String key = required(doc, "sourceKey", 64, 64);
        String url = required(doc, "sourceUrl", 1, 1000);
        require(url.matches("https://csai\\.jbnu\\.ac\\.kr/bbs/csai/\\d+/\\d+/artclView\\.do"));
        require(key.equals(hash(url)) && path.getFileName().toString().equals(key + ".json"));
        JsonNode source = read(root.resolve("media/evidence/" + key + ".json"));
        for (String field : new String[]{"sourceUrl", "title", "sourceDate", "tag"}) {
            require(doc.path(field).isTextual() && doc.path(field).equals(source.path(field)));
        }
        String title = required(doc, "title", 1, 500);
        String tag = required(doc, "tag", 1, 30);
        LocalDate date = LocalDate.parse(doc.path("sourceDate").asText());
        require(!date.isAfter(LocalDate.now(ZoneId.of("Asia/Seoul"))) && date.getYear() >= 2000);
        StringBuilder evidence = new StringBuilder(source.path("rawOfficialPageText").asText());
        for (JsonNode image : source.path("images")) {
            String sha = image.path("sha256").asText();
            require(sha.matches("[a-f0-9]{64}"));
            Path ocr = root.resolve("media/ocr/" + sha + ".json");
            if (Files.isRegularFile(ocr)) { evidence.append('\n').append(read(ocr).path("text").asText()); }
        }
        String text = evidence.toString();
        text = text.substring(0, text.offsetByCodePoints(0, Math.min(16000, text.codePointCount(0, text.length()))));
        String digest = required(doc, "evidenceHash", 64, 64);
        require(hash(text).equals(digest));
        String summary = required(doc, "summary", 40, 2000);
        require(doc.path("facts").isArray() && doc.path("facts").size() == 2
                && doc.path("questions").isArray() && doc.path("questions").size() == 2);
        Set<String> quotes = new HashSet<>();
        StringBuilder content = new StringBuilder(summary);
        for (JsonNode fact : doc.path("facts")) {
            String quote = required(fact, "evidenceQuote", 5, 120);
            require(quote.strip().split("\\s+").length <= 12 && compact(text).contains(compact(quote)));
            quotes.add(compact(quote));
            content.append("\n- ").append(required(fact, "fact", 5, 500)).append(" [원문: ").append(quote).append(']');
        }
        for (JsonNode question : doc.path("questions")) {
            require(quotes.contains(compact(required(question, "expectedAnswerQuote", 5, 120))));
            required(question, "question", 8, 300);
        }
        return new DiscoveryKnowledge(key, title, url, date, tag, digest,
                required(doc, "model", 1, 100), content.toString());
    }

    private boolean flagged(Path path) throws Exception {
        Path review = root.resolve("quality/corpus/" + path.getFileName());
        if (!Files.isRegularFile(review)) { return false; }
        JsonNode report = read(review);
        String recordHash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path)));
        return "corpus".equals(report.path("kind").asText())
                && "flagged".equals(report.path("status").asText())
                && recordHash.equals(report.path("recordHash").asText())
                && report.path("review").path("supported").isBoolean()
                && !report.path("review").path("supported").asBoolean()
                && report.path("review").path("issues").isArray()
                && !report.path("review").path("issues").isEmpty();
    }

    private JsonNode read(Path path) throws Exception {
        require(Files.isRegularFile(path) && Files.size(path) <= 200000);
        return mapper.readTree(path.toFile());
    }
    private static String required(JsonNode node, String field, int min, int max) {
        JsonNode value = node.path(field);
        require(value.isTextual() && value.asText().length() >= min && value.asText().length() <= max);
        return value.asText();
    }
    private static String hash(String value) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    }
    private static String compact(String value) { return value.replaceAll("(?U)\\s+", ""); }
    private static void require(boolean valid) { if (!valid) { throw new IllegalArgumentException("Unverified knowledge record"); } }
}
