package com.example.coalawebbackend.api.notification.service;

import com.example.coalawebbackend.domain.notification.entity.Notification;
import com.example.coalawebbackend.domain.notification.repository.NotificationRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor
public class NotificationWriter {
    private final NotificationRepository repository;
    private final ApplicationEventPublisher events;
    public record Changed(Long userId) {}
    @Transactional
    public void save(Notification notification) {
        repository.save(notification);
        events.publishEvent(new Changed(notification.getUser().getId()));
    }
}
