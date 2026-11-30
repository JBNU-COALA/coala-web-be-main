package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.archive.entity.*;
import com.example.coalawebbackend.domain.archive.repository.ArchiveItemRepository;
import com.example.coalawebbackend.domain.attachment.entity.*;
import com.example.coalawebbackend.domain.attachment.repository.AttachmentRepository;
import com.example.coalawebbackend.domain.info.repository.InfoArticleRepository;
import com.example.coalawebbackend.infra.storage.FileStorage;
import java.util.Objects;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Projects verified bot publications into the library; human edits and deletions remain authoritative. */
@Slf4j
@Service
@RequiredArgsConstructor
public class ResearchArchiveImportService {
    private final InfoArticleRepository papers;
    private final ArchiveItemRepository archives;
    private final AttachmentRepository attachments;
    private final KoraAccountService kora;
    private final FileStorage storage;

    @Transactional
    public int importPapers() {
        var author = kora.getOrCreate();
        int count = 0;
        for (var paper : papers.findByAuthor_IdOrderBySourceDateDescIdDesc(author.getId())) {
            if (paper.getPublicationKey() == null || paper.getPublicationYear() == null || paper.isHumanEdited()) { continue; }
            String content = paper.getContent().split("\n\n\\[첨부 자료\\]\n", 2)[0];
            String source = section(content, "공개 원문");
            if (source.isBlank()) { source = section(content, "출처"); }
            if (!source.startsWith("https://") || source.length() > 500) { continue; }
            String lab = paper.getMeta().replaceFirst(" · \\d{4}$", "");
            String summary = section(content, "핵심 요약").replaceFirst("^- ", "");
            if (summary.length() > 500) { summary = summary.substring(0, 497) + "…"; }
            var item = archives.findByPaperId(paper.getId()).orElse(null);
            if (item == null) {
                item = archives.save(ArchiveItem.builder().category(ArchiveCategory.LABS)
                        .owner(author).ownerName("코라").title(paper.getTitle()).summary(summary)
                        .labName(lab).materialType("PAPER").publicationYear(paper.getPublicationYear())
                        .paperId(paper.getId()).managed(true).content(content).sourceUrl(source)
                        .repositoryUrl("").tags("논문," + paper.getPublicationYear()).build());
                count++;
            } else {
                item = archives.findForUpdate(item.getId()).orElseThrow();
            }
            if (!item.isManaged() || item.isRemoved()) { continue; }
            item.refreshPaper(paper.getTitle(), summary, lab, paper.getPublicationYear(), content, source);
            var active = attachments.findByTargetTypeAndTargetIdAndStatus(
                    AttachmentTargetType.ARCHIVE, item.getId(), AttachmentStatus.ACTIVE);
            if (!active.isEmpty()) { continue; }
            for (var pdf : attachments.findByTargetTypeAndTargetIdAndStatus(
                    AttachmentTargetType.INFO_ARTICLE, paper.getId(), AttachmentStatus.ACTIVE)) {
                if (!Objects.equals(pdf.getContentType(), "application/pdf") || !storage.exists(pdf.getStoragePath())) { continue; }
                var copy = Attachment.builder().uploader(author).fileCategory(FileCategory.ATTACHMENT)
                        .originalName(pdf.getOriginalName()).storedName(pdf.getStoredName())
                        .storagePath(pdf.getStoragePath()).contentType(pdf.getContentType()).fileSize(pdf.getFileSize())
                        .extension(pdf.getExtension()).checksum(pdf.getChecksum()).build();
                copy.activate(AttachmentTargetType.ARCHIVE, item.getId(), 0, true);
                copy = attachments.save(copy);
                item.attachPaper("/media/attachments/" + copy.getId() + "/download");
                break;
            }
        }
        if (count > 0) { log.info("Registered {} verified papers in the research archive", count); }
        return count;
    }

    private String section(String content, String heading) {
        String marker = "[" + heading + "]\n";
        int start = content.indexOf(marker);
        return start < 0 ? "" : content.substring(start + marker.length()).lines().findFirst().orElse("").strip();
    }
}
