package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.moderation.service.ContentSafetyService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class ResearchCatalogImportServiceTest {
    @TempDir Path root;
    private final InfoArticleRepository articles = mock(InfoArticleRepository.class);
    private final UserRepository users = mock(UserRepository.class);
    private final KoraAccountService kora = mock(KoraAccountService.class);
    private final ContentSafetyService safety = mock(ContentSafetyService.class);
    private final MarkdownArchiveService archive = mock(MarkdownArchiveService.class);
    private static final String LAB = "고성능컴퓨팅연구실 : 윤수경교수님";
    private static final String EVIDENCE = "https://sites.google.com/site/skyoon217/publications";

    @Test
    void importsOldPapersWithYearPrecisionAndDeduplicatesAcrossRetries() throws Exception {
        List<InfoArticle> saved = new ArrayList<>();
        when(articles.findByPublicationKey(any())).thenAnswer(call -> saved.stream()
                .filter(a -> a.getPublicationKey().equals(call.getArgument(0))).findFirst());
        when(articles.save(any())).thenAnswer(call -> {
            InfoArticle article = call.getArgument(0);
            saved.add(article);
            return article;
        });
        write(LAB, List.of(paper(2010, EVIDENCE)));
        ResearchCatalogImportService service = service();
        assertThat(service.importCatalogues()).isEqualTo(1);
        ResearchCatalogImportService.Paper enriched = new ResearchCatalogImportService.Paper(
                "A verified research title", List.of("S. Yoon"), 2010, "Conference", "10.5678/updated-doi",
                "https://doi.org/10.5678/updated-doi", EVIDENCE,
                "공식 연구실의 공개 서지정보를 기준으로 정리한 연구 논문입니다.", null, null);
        write(LAB, List.of(enriched));
        assertThat(service.importCatalogues()).isZero();
        assertThat(saved).hasSize(1);
        assertThat(saved.getFirst().getPublicationYear()).isEqualTo(2010);
        assertThat(saved.getFirst().getContent()).contains("발표 연도: 2010년", EVIDENCE);
        assertThat(saved.getFirst().getContent()).contains("10.5678/updated-doi");
        assertThat(service.importCatalogues()).isZero();
        assertThat(saved).hasSize(1);
    }

    @Test
    void sameTitleAndYearWithDifferentAuthorsRemainSeparatePublications() throws Exception {
        List<InfoArticle> saved = new ArrayList<>();
        when(articles.findByPublicationKey(any())).thenAnswer(call -> saved.stream()
                .filter(a -> a.getPublicationKey().equals(call.getArgument(0))).findFirst());
        when(articles.findAllByPublicationYearAndTitleIgnoreCaseAndMeta(any(), any(), any()))
                .thenAnswer(call -> List.copyOf(saved));
        when(articles.save(any())).thenAnswer(call -> { InfoArticle article=call.getArgument(0); saved.add(article); return article; });
        var first = paper(2025, EVIDENCE);
        var second = new ResearchCatalogImportService.Paper(first.title(), List.of("Other Author", "S. Yoon"),
                2025, "Another Conference", null, "https://example.org/another-publication", EVIDENCE,
                "서로 다른 저자와 학회에서 발표한 별도 연구 자료입니다.", null, null);
        write(LAB, List.of(first));
        var service = service();
        assertThat(service.importCatalogues()).isEqualTo(1);
        write(LAB, List.of(first, second));
        assertThat(service.importCatalogues()).isEqualTo(1);
        assertThat(service.importCatalogues()).isZero();
        assertThat(saved).hasSize(2);
        assertThat(saved.get(0).getPublicationKey()).isNotEqualTo(saved.get(1).getPublicationKey());
    }

    @Test
    void correctedYearKeepsTheOriginalArticleAndItsAttachments() throws Exception {
        InfoArticle existing = InfoArticle.builder().id(42L).publicationKey("old-key").publicationManaged(true)
                .publicationYear(2020).title("A verified research title").meta(LAB + " · 2020")
                .content("- 저자: S. Yoon\n\n[출처]\nhttps://doi.org/10.1234/example\n\n[첨부 자료]\n[PDF](/media/attachments/9/download)").build();
        when(articles.findByTitleIgnoreCaseAndPublicationYearIsNotNull(any())).thenReturn(List.of(existing));
        when(articles.findForUpdate(42L)).thenReturn(Optional.of(existing));
        write(LAB, List.of(paper(2021, EVIDENCE)));
        assertThat(service().importCatalogues()).isZero();
        assertThat(existing.getPublicationYear()).isEqualTo(2021);
        assertThat(existing.getMeta()).isEqualTo(LAB + " · 2021");
        assertThat(existing.getContent()).contains("/media/attachments/9/download", "발표 연도: 2021년");
        org.mockito.Mockito.verify(articles, org.mockito.Mockito.never()).save(any());
    }

    @Test
    void manualEditsDisableFutureAutomaticEnrichment() throws Exception {
        InfoArticle edited = InfoArticle.builder().publicationKey("legacy-key").publicationManaged(true)
                .publicationYear(2020).title("A verified research title").content("previous content").build();
        edited.update(com.example.coalawebbackend.domain.info.entity.InfoCategory.LAB, "논문",
                edited.getTitle(), LAB + " · 2020", "코라", java.time.LocalDate.of(2020, 1, 1),
                "관리자가 직접 수정한 설명", "https://example.org/logo.png");
        when(articles.findAllByPublicationYearAndTitleIgnoreCaseAndMeta(any(), any(), any()))
                .thenReturn(List.of(edited));
        write(LAB, List.of(paper(2020, EVIDENCE)));
        assertThat(service().importCatalogues()).isZero();
        assertThat(edited.getContent()).isEqualTo("관리자가 직접 수정한 설명");
        assertThat(edited.isPublicationManaged()).isFalse();
        verifyNoInteractions(archive);
    }

    @Test
    void rejectsWholeFileWithUnknownLabOrMissingAffiliationEvidence() throws Exception {
        write("unknown lab", List.of(paper(2020, EVIDENCE)));
        assertThat(service().importCatalogues()).isZero();
        write(LAB, List.of(paper(2020, EVIDENCE), paper(2021, "https://unrelated.example/papers")));
        assertThat(service().importCatalogues()).isZero();
        verifyNoInteractions(articles, archive);
    }

    @Test
    void approvedResearchSourceLabIsImportedBeforeAnyMemberRegistersIt() throws Exception {
        String approved = "자연언어학습연구실 : 송현제교수님";
        Files.writeString(root.resolve("research-sources.json"),
                new ObjectMapper().writeValueAsString(java.util.Map.of(approved, List.of("https://lab.example.org"), "empty lab", List.of())));
        when(articles.save(any())).thenAnswer(invocation -> invocation.getArgument(0));
        write(approved, List.of(paper(2020, EVIDENCE)));
        assertThat(service().importCatalogues()).isEqualTo(1);
        write("empty lab", List.of(paper(2020, EVIDENCE)));
        assertThat(service().importCatalogues()).isZero();
    }

    @Test
    void unreadableApprovedSourcesFallBackToMemberLabs() throws Exception {
        Files.writeString(root.resolve("research-sources.json"), "not json");
        write("unknown lab", List.of(paper(2020, EVIDENCE)));
        assertThat(service().importCatalogues()).isZero();
        verifyNoInteractions(articles, archive);
    }

    @Test
    void stagingIsNeverImported() throws Exception {
        Path staging = root.resolve("staging/research");
        Files.createDirectories(staging);
        Files.writeString(staging.resolve("unreviewed.json"), "{\"papers\":[]}");
        assertThat(service().importCatalogues()).isZero();
        verifyNoInteractions(articles, archive);
    }

    private ResearchCatalogImportService service() {
        when(users.findDistinctLabNames()).thenReturn(List.of(LAB));
        when(kora.getOrCreate()).thenReturn(User.builder().id(1L).build());
        return new ResearchCatalogImportService(articles, users, kora, safety, archive, root.toString());
    }

    private ResearchCatalogImportService.Paper paper(int year, String evidence) {
        return new ResearchCatalogImportService.Paper("A verified research title", List.of("S. Yoon"), year,
                "Conference", "10.1234/example", "https://doi.org/10.1234/example", evidence,
                "공식 연구실의 공개 서지정보를 기준으로 정리한 연구 논문입니다.", null, null);
    }

    private void write(String lab, List<ResearchCatalogImportService.Paper> papers) throws Exception {
        Files.createDirectories(root.resolve("research"));
        new ObjectMapper().writeValue(root.resolve("research/lab.json").toFile(),
                new ResearchCatalogImportService.Catalog(lab, List.of(EVIDENCE), papers));
    }
}
