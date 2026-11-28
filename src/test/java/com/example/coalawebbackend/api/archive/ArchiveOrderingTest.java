package com.example.coalawebbackend.api.archive;

import static org.assertj.core.api.Assertions.assertThat;

import com.example.coalawebbackend.api.archive.service.ArchiveItemService;
import com.example.coalawebbackend.domain.archive.entity.ArchiveCategory;
import com.example.coalawebbackend.domain.archive.entity.ArchiveItem;
import com.example.coalawebbackend.domain.archive.repository.ArchiveItemRepository;
import com.example.coalawebbackend.domain.attachment.service.AttachmentService;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import java.time.LocalDate;
import java.time.LocalDateTime;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.util.ReflectionTestUtils;

@DataJpaTest(showSql = false)
@Import(ArchiveItemService.class)
class ArchiveOrderingTest {
    @Autowired ArchiveItemRepository rows;
    @Autowired ArchiveItemService service;
    @MockitoBean AttachmentService attachments;
    @MockitoBean PermissionService permissions;

    @Test void lateImportsOfOlderPapersDoNotMoveAheadOfNewerYears() {
        var newest = paper("New", "Lab A", 2026);
        var oldest = paper("Old", "Lab A", 2010);
        var middle = paper("Middle", "Lab A", 2024);
        assertThat(oldest.getId()).isGreaterThan(newest.getId());
        assertThat(service.getItems("labs", null)).extracting(item -> item.id())
                .containsExactly(newest.getId(), middle.getId(), oldest.getId());
        assertThat(service.getItems("labs", "2024")).extracting(item -> item.id())
                .containsExactly(middle.getId());
        assertThat(rows.findById(newest.getId()).orElseThrow().getEventDate()).isNull();
    }

    @Test void sameYearUsesLabAndTitleInsteadOfInsertionOrder() {
        var first = paper("Alpha", "Lab A", 2025);
        var last = paper("Alpha", "Lab Z", 2025);
        var second = paper("zeta", "Lab A", 2025);
        assertThat(service.getItems("labs", null)).extracting(item -> item.id())
                .containsExactly(first.getId(), second.getId(), last.getId());
    }

    @Test void actualEventDatesParticipateInChronologyAndUnknownDatesComeLast() {
        var unknown = paper("Unknown", "Lab A", null);
        var old = paper("Old", "Lab A", 2020);
        var event = rows.saveAndFlush(ArchiveItem.builder().category(ArchiveCategory.LABS)
                .ownerName("Member").title("Seminar").summary("Summary").labName("Lab A")
                .eventDate(LocalDate.of(2025, 6, 1)).materialType("SEMINAR")
                .content("Content").sourceUrl("").repositoryUrl("").tags("").build());
        var newest = paper("New", "Lab A", 2026);
        assertThat(service.getItems("labs", null)).extracting(item -> item.id())
                .containsExactly(newest.getId(), event.getId(), old.getId(), unknown.getId());
    }

    @Test void removedItemsStayHiddenAndAgentsKeepNewestRegistrationFirst() {
        var hidden = paper("Removed", "Lab A", 2027);
        hidden.removePaper();
        var visible = paper("Visible", "Lab A", 2024);
        var first = agent("First");
        var second = agent("Second");
        assertThat(service.getItems("agents", null)).extracting(item -> item.id())
                .containsExactly(second.getId(), first.getId());
        assertThat(service.getItems("all", null)).extracting(item -> item.id())
                .containsExactly(visible.getId(), second.getId(), first.getId());
    }

    private ArchiveItem paper(String title, String lab, Integer year) {
        return rows.saveAndFlush(ArchiveItem.builder().category(ArchiveCategory.LABS)
                .ownerName("Kora").title(title).summary("Summary").labName(lab)
                .materialType("PAPER").publicationYear(year).content("Content")
                .sourceUrl("").repositoryUrl("").tags("").build());
    }

    private ArchiveItem agent(String title) {
        var item = ArchiveItem.builder().category(ArchiveCategory.AGENTS)
                .ownerName("Member").title(title).summary("Summary").labName("")
                .materialType("AGENT").content("Content").sourceUrl("").repositoryUrl("").tags("").build();
        ReflectionTestUtils.setField(item, "createdAt", LocalDateTime.now());
        return rows.saveAndFlush(item);
    }
}
