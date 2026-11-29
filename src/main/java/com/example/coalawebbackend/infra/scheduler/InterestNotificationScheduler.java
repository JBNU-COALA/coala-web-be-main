package com.example.coalawebbackend.infra.scheduler;

import com.example.coalawebbackend.api.notification.service.InterestNotificationService;
import com.example.coalawebbackend.domain.notification.repository.InfoInterestPreferenceRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component @RequiredArgsConstructor @Slf4j
public class InterestNotificationScheduler {
    private final InfoInterestPreferenceRepository preferences;
    private final InterestNotificationService service;
    @Scheduled(fixedDelayString = "${app.notifications.interests.delay-ms:60000}", initialDelay = 60000)
    public void deliver() {
        for (Long userId : preferences.enabledUsers()) {
            try { service.deliver(userId); }
            catch (RuntimeException error) { log.warn("Interest notification delivery will retry: {}", error.getClass().getSimpleName()); }
        }
    }
}
