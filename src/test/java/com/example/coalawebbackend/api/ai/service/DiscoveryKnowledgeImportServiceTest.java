package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

import com.example.coalawebbackend.domain.knowledge.repository.DiscoveryKnowledgeRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class DiscoveryKnowledgeImportServiceTest {
    @TempDir Path root;
    private final ObjectMapper mapper = new ObjectMapper();
    private final String url = "https://csai.jbnu.ac.kr/bbs/csai/4929/123/artclView.do";
    private final String text = "신청 기간은 11월 20일까지입니다. 대상은 컴퓨터공학부 재학생입니다. 자세한 내용은 학과 공지를 확인해 주세요.";

    @Test
    void quarantinesOnlyExactReviewedBytesAndAllowsCorrectedArtifact() throws Exception {
        Path path = fixture("신청 기간은 11월 20일까지입니다.", "학과 설명회");
        var repository = mock(DiscoveryKnowledgeRepository.class);
        var service = new DiscoveryKnowledgeImportService(repository, root.toString());
        Files.createDirectories(root.resolve("quality/corpus"));
        mapper.writeValue(root.resolve("quality/corpus/" + path.getFileName()).toFile(), Map.of(
                "kind", "corpus", "status", "flagged", "recordHash", hash(Files.readString(path)),
                "review", Map.of("supported", false, "issues", List.of(Map.of("detail", "unsupported statement")))));
        assertThatThrownBy(() -> service.validate(path)).isInstanceOf(IllegalArgumentException.class);
        service.importKnowledge();
        verify(repository).deleteById(hash(url));
        Files.writeString(path, Files.readString(path) + "\n");
        assertThat(service.validate(path).getSourceUrl()).isEqualTo(url);
    }

    @Test
    void acceptsGroundedRecordAndRejectsInventedQuoteAndChangedMetadata() throws Exception {
        Path path = fixture("신청 기간은 11월 20일까지입니다.", "학과 설명회");
        var service = new DiscoveryKnowledgeImportService(mock(DiscoveryKnowledgeRepository.class), root.toString());
        assertThat(service.validate(path).getSourceUrl()).isEqualTo(url);
        fixture("신청 기간은 12월 31일까지입니다.", "학과 설명회");
        assertThatThrownBy(() -> service.validate(path)).isInstanceOf(IllegalArgumentException.class);
        fixture("신청 기간은 11월 20일까지입니다.", "변조된 제목");
        assertThatThrownBy(() -> service.validate(path)).isInstanceOf(IllegalArgumentException.class);
    }

    @Test
    void rejectsEvidenceChangedAfterModelProcessing() throws Exception {
        Path path = fixture("신청 기간은 11월 20일까지입니다.", "학과 설명회");
        Path evidence = root.resolve("media/evidence/" + hash(url) + ".json");
        Files.writeString(evidence, Files.readString(evidence).replace("11월 20일", "11월 21일"));
        var service = new DiscoveryKnowledgeImportService(mock(DiscoveryKnowledgeRepository.class), root.toString());
        assertThatThrownBy(() -> service.validate(path)).isInstanceOf(IllegalArgumentException.class);
    }

    private Path fixture(String quote, String title) throws Exception {
        String key = hash(url);
        Files.createDirectories(root.resolve("media/evidence"));
        Files.createDirectories(root.resolve("knowledge"));
        mapper.writeValue(root.resolve("media/evidence/" + key + ".json").toFile(),
                Map.of("sourceUrl", url, "title", "학과 설명회", "tag", "학부", "sourceDate", "2026-11-01", "rawOfficialPageText", text, "images", List.of()));
        Path path = root.resolve("knowledge/" + key + ".json");
        var doc = new java.util.LinkedHashMap<String, Object>();
        doc.put("sourceKey", key); doc.put("sourceUrl", url); doc.put("title", title); doc.put("tag", "학부");
        doc.put("sourceDate", "2026-11-01"); doc.put("evidenceHash", hash(text)); doc.put("model", "gpt-6.2-sol");
        doc.put("summary", "컴퓨터공학부 재학생을 대상으로 진행한 학과 설명회의 신청 기한과 참가 대상을 안내한 과거 공지입니다.");
        doc.put("facts", List.of(Map.of("fact", "설명회 신청 기한 안내", "evidenceQuote", quote), Map.of("fact", "재학생 대상 설명회", "evidenceQuote", "대상은 컴퓨터공학부 재학생입니다.")));
        doc.put("questions", List.of(Map.of("question", "설명회 신청 기한은 언제인가요?", "expectedAnswerQuote", quote), Map.of("question", "설명회 참가 대상은 누구인가요?", "expectedAnswerQuote", "대상은 컴퓨터공학부 재학생입니다.")));
        mapper.writeValue(path.toFile(), doc); return path;
    }
    private String hash(String value) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    }
}
