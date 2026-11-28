package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.attachment.entity.Attachment;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.infra.storage.FileStorage;
import com.example.coalawebbackend.infra.storage.MarkdownArchiveService;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.test.util.ReflectionTestUtils;

class CollectedMediaImportServiceTest {
    @TempDir Path root;
    private final InfoArticleRepository articles = mock(InfoArticleRepository.class);
    private final AttachmentRepository attachments = mock(AttachmentRepository.class);
    private final FileStorage storage = mock(FileStorage.class);
    private final MarkdownArchiveService archive = mock(MarkdownArchiveService.class);
    private final KoraAccountService kora = mock(KoraAccountService.class);
    private static final String URL = "https://csai.jbnu.ac.kr/bbs/csai/4929/123/artclView.do";
    private static final String SHA = "a".repeat(64);

    @Test
    void importedMediaIsAttachedOnceAndUsesExistingDownloadRoute() throws Exception {
        InfoArticle article = setup();
        Set<String> checksums = new HashSet<>();
        when(attachments.existsByTargetTypeAndTargetIdAndChecksum(any(),any(),any()))
                .thenAnswer(call -> checksums.contains(call.getArgument(2)));
        when(attachments.save(any())).thenAnswer(call -> {
            Attachment a = call.getArgument(0);
            ReflectionTestUtils.setField(a,"id",22L);
            checksums.add(a.getChecksum());
            return a;
        });
        when(storage.exists(any())).thenReturn(true);
        write(new CollectedMediaImportService.Item(URL,null,null,null,List.of(asset("jpg",true)),null,null));
        assertThat(service().importMedia()).isEqualTo(1);
        assertThat(article.getImageUrl()).isEqualTo("/media/attachments/22/download");
        assertThat(article.getContent()).contains("![공식 자료 이미지](/media/attachments/22/download)");
        assertThat(service().importMedia()).isZero();
    }

    @Test
    void paperTitleCapitalizationStillAttachesPdfWithItsLicense() throws Exception {
        InfoArticle article = setup();
        ReflectionTestUtils.setField(article,"title","Verified research title");
        ReflectionTestUtils.setField(article,"publicationYear",2025);
        ReflectionTestUtils.setField(article,"meta","Lab · 2025");
        when(storage.exists(any())).thenReturn(true);
        when(attachments.save(any())).thenAnswer(call -> {
            Attachment a = call.getArgument(0); ReflectionTestUtils.setField(a,"id",23L); return a;
        });
        write(new CollectedMediaImportService.Item(URL,"Verified Research Title",2025,"Lab",List.of(asset("pdf",true)),null,null));
        assertThat(service().importMedia()).isEqualTo(1);
        assertThat(article.getContent()).contains("/media/attachments/23/download", "https://creativecommons.org/licenses/by/4.0/");
    }

    @Test
    void sameTitleAndYearFromAnotherPublicationCannotSupplyThePdf() throws Exception {
        InfoArticle article = setup();
        ReflectionTestUtils.setField(article,"title","Same title");
        ReflectionTestUtils.setField(article,"publicationYear",2025);
        ReflectionTestUtils.setField(article,"meta","Lab · 2025");
        write(new CollectedMediaImportService.Item("https://example.org/different-paper", "Same title", 2025, "Lab", List.of(asset("pdf",true)), null, null));
        assertThat(service().importMedia()).isZero();
        verifyNoInteractions(storage, attachments, archive);
    }

    @Test
    void manualEditCommittedBeforeTheLockPreventsMediaImport() throws Exception {
        setup();
        InfoArticle edited = InfoArticle.builder().id(7L).title("Official notice")
                .content("사람이 수정한 본문\n" + URL).imageUrl("manual-image").humanEdited(true).build();
        when(articles.findForUpdate(7L)).thenReturn(Optional.of(edited));
        write(new CollectedMediaImportService.Item(URL,null,null,null,List.of(asset("jpg",true)),null,null));
        assertThat(service().importMedia()).isZero();
        assertThat(edited.getContent()).isEqualTo("사람이 수정한 본문\n" + URL);
        assertThat(edited.getImageUrl()).isEqualTo("manual-image");
        verifyNoInteractions(storage, attachments, archive);
    }

    @Test
    void unlicensedPdfAndMismatchedPaperIdentityAreNotAttached() throws Exception {
        setup();
        write(new CollectedMediaImportService.Item(URL,null,null,null,List.of(asset("pdf",false)),null,null));
        assertThat(service().importMedia()).isZero();
        write(new CollectedMediaImportService.Item(URL,"Different paper",2024,"Lab",List.of(asset("jpg",true)),null,null));
        assertThat(service().importMedia()).isZero();
        verifyNoInteractions(storage,archive);
    }

    private InfoArticle setup() {
        when(kora.getOrCreate()).thenReturn(User.builder().id(1L).build());
        InfoArticle article = InfoArticle.builder().id(7L).title("Official notice").content("본문\n"+URL).imageUrl("logo").build();
        when(articles.findByAuthor_IdOrderBySourceDateDescIdDesc(1L)).thenReturn(List.of(article));
        when(articles.findForUpdate(7L)).thenReturn(Optional.of(article));
        return article;
    }
    private CollectedMediaImportService service() {
        return new CollectedMediaImportService(articles,attachments,storage,archive,kora,root.toString());
    }
    private CollectedMediaImportService.Asset asset(String extension, boolean allowed) {
        return new CollectedMediaImportService.Asset("objects/aa/"+SHA+"."+extension,SHA,extension,
                extension.equals("pdf")?"application/pdf":"image/jpeg",1200,"source."+extension,allowed,"https://creativecommons.org/licenses/by/4.0/");
    }
    private void write(CollectedMediaImportService.Item item) throws Exception {
        Files.createDirectories(root.resolve("media"));
        new ObjectMapper().writeValue(root.resolve("media/manifest.json").toFile(),
                new CollectedMediaImportService.Manifest(List.of(item)));
    }
}
