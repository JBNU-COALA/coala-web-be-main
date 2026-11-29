package com.example.coalawebbackend.infra.scheduler;

import com.example.coalawebbackend.api.ai.service.CollectedMediaImportService;
import com.example.coalawebbackend.api.ai.service.DiscoveryKnowledgeImportService;
import com.example.coalawebbackend.api.ai.service.HermesContentSnapshot;
import com.example.coalawebbackend.api.ai.service.HermesMaintenanceService;
import com.example.coalawebbackend.api.ai.service.InfoDiscoveryImportService;
import com.example.coalawebbackend.api.ai.service.ResearchCatalogImportService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@ConditionalOnProperty(name = "app.ai.discovery.enabled", havingValue = "true", matchIfMissing = true)
@RequiredArgsConstructor
public class InfoDiscoveryScheduler {

    private final ClusterJobLock jobLock;

    private final InfoDiscoveryImportService importService;
    private final ResearchCatalogImportService researchImportService;
    private final com.example.coalawebbackend.api.ai.service.ResearchArchiveImportService researchArchive;
    private final CollectedMediaImportService mediaImportService;
    private final DiscoveryKnowledgeImportService knowledgeImportService;
    private final HermesContentSnapshot maintenanceSnapshot;
    private final HermesMaintenanceService maintenanceService;

    @EventListener(ApplicationReadyEvent.class)
    public void initializeDiscovery() {
        jobLock.run(1, () -> {
        importService.ensureKoraAccount();
        importService.exportLabTargets();
        logImported(importService.importLatestDiscoveries());
        researchImportService.importCatalogues();
        mediaImportService.importMedia();
        researchArchive.importPapers();
        knowledgeImportService.importKnowledge();
        importService.exportPublishedIndex();
        maintenanceService.importReviews();
        maintenanceSnapshot.export();
        maintenanceService.exportReceipts();
        });
    }

    @Scheduled(cron = "${app.ai.discovery.lab-export-cron:0 30 7 * * *}", zone = "Asia/Seoul")
    public void exportLabTargets() {
        jobLock.run(1, importService::exportLabTargets);
    }

    @Scheduled(
            initialDelayString = "${app.ai.discovery.import-initial-delay:PT2M}",
            fixedDelayString = "${app.ai.discovery.import-delay:PT15M}"
    )
    public void importDiscoveries() {
        jobLock.run(1, () -> {
        logImported(importService.importLatestDiscoveries());
        researchImportService.importCatalogues();
        mediaImportService.importMedia();
        researchArchive.importPapers();
        knowledgeImportService.importKnowledge();
        importService.exportPublishedIndex();
        maintenanceService.importReviews();
        maintenanceSnapshot.export();
        maintenanceService.exportReceipts();
        });
    }

    private void logImported(int imported) {
        if (imported > 0) {
            log.info("Imported {} AI-discovered information articles", imported);
        }
    }
}
