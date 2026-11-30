package com.example.coalawebbackend.api.ai.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.domain.archive.entity.ArchiveItem;
import com.example.coalawebbackend.domain.archive.repository.ArchiveItemRepository;
import com.example.coalawebbackend.domain.attachment.entity.*;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.info.entity.InfoArticle;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.infra.storage.FileStorage;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

class ResearchArchiveImportServiceTest {
    final InfoArticleRepository papers = mock(InfoArticleRepository.class);
    final ArchiveItemRepository archives = mock(ArchiveItemRepository.class);
    final AttachmentRepository attachments = mock(AttachmentRepository.class);
    final KoraAccountService kora = mock(KoraAccountService.class);
    final FileStorage storage = mock(FileStorage.class);
    final Map<Long, ArchiveItem> saved = new HashMap<>();
    final ResearchArchiveImportService service = new ResearchArchiveImportService(papers, archives, attachments, kora, storage);

    InfoArticle setup() {
        User bot = User.builder().id(1L).build();
        when(kora.getOrCreate()).thenReturn(bot);
        InfoArticle paper = InfoArticle.builder().title("Long paper title ".repeat(15)).publicationKey("verified")
                .publicationYear(2024).meta("연구실 A · 2024").content("[핵심 요약]\n- 논문 요약입니다.\n\n[출처]\nhttps://example.org/paper\n\n[첨부 자료]\nold attachment").build();
        ReflectionTestUtils.setField(paper, "id", 9L);
        when(papers.findByAuthor_IdOrderBySourceDateDescIdDesc(1L)).thenReturn(List.of(paper));
        when(archives.findByPaperId(any())).thenAnswer(c -> Optional.ofNullable(saved.get(c.getArgument(0))));
        when(archives.save(any())).thenAnswer(c -> { ArchiveItem item = c.getArgument(0); ReflectionTestUtils.setField(item,"id",7L); saved.put(item.getPaperId(),item); return item; });
        when(archives.findForUpdate(7L)).thenAnswer(c -> Optional.of(saved.get(9L)));
        return paper;
    }

    @Test void registersLongTitlesAndYearWithoutInventingDateAndIsIdempotent() {
        setup();
        assertThat(service.importPapers()).isEqualTo(1);
        ArchiveItem item = saved.get(9L);
        assertThat(item.getTitle().length()).isGreaterThan(150);
        assertThat(item.getEventDate()).isNull();
        assertThat(item.getPublicationYear()).isEqualTo(2024);
        assertThat(item.getLabName()).isEqualTo("연구실 A");
        assertThat(item.getContent()).doesNotContain("old attachment");
        assertThat(service.importPapers()).isZero();
    }

    @Test void copiesPdfReferenceIntoArchiveWithoutRetargetingInformationAttachment() {
        setup();
        Attachment pdf = Attachment.builder().storagePath("s3:objects/paper.pdf").contentType("application/pdf")
                .originalName("paper.pdf").storedName("paper.pdf").extension("pdf").checksum("abc").fileSize(12).build();
        pdf.activate(AttachmentTargetType.INFO_ARTICLE,9L,0,false);
        when(attachments.findByTargetTypeAndTargetIdAndStatus(AttachmentTargetType.INFO_ARTICLE,9L,AttachmentStatus.ACTIVE)).thenReturn(List.of(pdf));
        when(storage.exists(any())).thenReturn(true);
        when(attachments.save(any())).thenAnswer(c -> { Attachment a=c.getArgument(0); ReflectionTestUtils.setField(a,"id",30L); assertThat(a.getTargetType()).isEqualTo(AttachmentTargetType.ARCHIVE); return a; });
        service.importPapers();
        assertThat(saved.get(9L).getSourceUrl()).isEqualTo("/media/attachments/30/download");
        assertThat(pdf.getTargetType()).isEqualTo(AttachmentTargetType.INFO_ARTICLE);
    }

    @Test void preservesManualEditsAndDoesNotRecreateDeletedPapers() {
        setup(); service.importPapers();
        ArchiveItem item=saved.get(9L);
        item.update(item.getCategory(),"직접 수정한 제목","요약","연구실 A",null,"PAPER","직접 쓴 본문","https://example.org/manual","","");
        clearInvocations(attachments);
        service.importPapers();
        assertThat(item.getTitle()).isEqualTo("직접 수정한 제목");
        verifyNoInteractions(attachments);
        item.removePaper(); service.importPapers();
        assertThat(saved).hasSize(1); assertThat(item.isRemoved()).isTrue();
    }

    @Test void excludesHumanEditedSourceArticles() {
        InfoArticle paper=setup(); ReflectionTestUtils.setField(paper,"humanEdited",true);
        assertThat(service.importPapers()).isZero(); verifyNoInteractions(archives,attachments);
    }

    @Test void refreshesManagedMetadataWhileKeepingTheCopiedPdfDestination() {
        var paper = setup();
        service.importPapers();
        var item = saved.get(9L);
        item.attachPaper("/media/attachments/30/download");
        ReflectionTestUtils.setField(paper, "title", "Corrected title");
        ReflectionTestUtils.setField(paper, "publicationYear", 2025);
        ReflectionTestUtils.setField(paper, "meta", "연구실 B · 2025");
        ReflectionTestUtils.setField(paper, "content", "[핵심 요약]\n- 새 요약\n\n[출처]\nhttps://example.org/updated");
        assertThat(service.importPapers()).isZero();
        assertThat(item.getTitle()).isEqualTo("Corrected title");
        assertThat(item.getSummary()).isEqualTo("새 요약");
        assertThat(item.getLabName()).isEqualTo("연구실 B");
        assertThat(item.getPublicationYear()).isEqualTo(2025);
        assertThat(item.getTags()).isEqualTo("논문,2025");
        assertThat(item.getContent()).contains("https://example.org/updated");
        assertThat(item.getSourceUrl()).isEqualTo("/media/attachments/30/download");
    }
}
