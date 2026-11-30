package com.example.coalawebbackend.api.notification.realtime;

import com.example.coalawebbackend.api.notification.service.NotificationWriter;
import java.nio.charset.StandardCharsets;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;
import org.springframework.transaction.event.TransactionalEventListener;

@Configuration @RequiredArgsConstructor @Slf4j
@ConditionalOnProperty(name = "app.notifications.realtime.enabled", havingValue = "true", matchIfMissing = true)
public class NotificationRealtimeConfig {
    public static final String CHANNEL = "notifications:changed:v1";
    public static final String JUDGE_CHANNEL = "judge:progress:v1";
    private final StringRedisTemplate redis;
    private final NotificationStream streams;

    @Bean
    public ThreadPoolTaskExecutor notificationEventsExecutor() {
        var executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(2); executor.setMaxPoolSize(4); executor.setQueueCapacity(500);
        executor.setThreadNamePrefix("notification-events-");
        return executor;
    }
    @Bean
    public RedisMessageListenerContainer notificationRedisListener(RedisConnectionFactory factory) {
        var container = new RedisMessageListenerContainer();
        container.setConnectionFactory(factory);
        container.setTaskExecutor(notificationEventsExecutor());
        container.addMessageListener((message, pattern) -> {
            try { streams.changed(Long.valueOf(new String(message.getBody(), StandardCharsets.UTF_8))); }
            catch (NumberFormatException ignored) { /* Ignore invalid broker messages. */ }
        }, new ChannelTopic(CHANNEL));
        container.addMessageListener((message, pattern) -> {
            try { streams.judgeProgress(Long.valueOf(new String(message.getBody(), StandardCharsets.UTF_8))); }
            catch (NumberFormatException ignored) { }
        }, new ChannelTopic(JUDGE_CHANNEL));
        return container;
    }
    @TransactionalEventListener
    public void judgeCommitted(JudgeProgressSignal event) { publish(JUDGE_CHANNEL, event.userId()); }
    @TransactionalEventListener
    public void committed(NotificationWriter.Changed event) { publish(CHANNEL, event.userId()); }
    private void publish(String channel, Long userId) {
        try {
            notificationEventsExecutor().execute(() -> {
                try { redis.convertAndSend(channel, userId.toString()); }
                catch (RuntimeException error) { log.warn("Notification signal unavailable; clients will reconcile from DB"); }
            });
        } catch (RuntimeException error) {
            log.warn("Notification signal queue full; clients will reconcile from DB");
        }
    }
}
