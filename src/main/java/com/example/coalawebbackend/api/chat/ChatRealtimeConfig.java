package com.example.coalawebbackend.api.chat;

import java.util.Arrays;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;
import org.springframework.web.socket.config.annotation.*;

@Configuration
@EnableWebSocket
@RequiredArgsConstructor
public class ChatRealtimeConfig implements WebSocketConfigurer {
    private final ChatWebSocketHandler handler;

    @Value("${app.cors.allowed-origins:http://localhost:3000,http://127.0.0.1:3000}")
    private String origins;

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        registry.addHandler(handler, "/api/chat/ws").setAllowedOrigins(Arrays.stream(origins.split(","))
                .map(String::trim).filter(s -> !s.isEmpty()).toArray(String[]::new));
    }

    @Bean
    @ConditionalOnProperty(name = "app.chat.realtime.enabled", havingValue = "true", matchIfMissing = true)
    public ThreadPoolTaskExecutor chatRedisExecutor() {
        ThreadPoolTaskExecutor executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(2);
        executor.setMaxPoolSize(4);
        executor.setQueueCapacity(1000);
        executor.setThreadNamePrefix("chat-events-");
        return executor;
    }

    @Bean
    @ConditionalOnProperty(name = "app.chat.realtime.enabled", havingValue = "true", matchIfMissing = true)
    public RedisMessageListenerContainer chatRedisListener(RedisConnectionFactory factory,
            ChatEventBridge bridge, ThreadPoolTaskExecutor chatRedisExecutor) {
        RedisMessageListenerContainer container = new RedisMessageListenerContainer();
        container.setConnectionFactory(factory);
        container.setTaskExecutor(chatRedisExecutor);
        container.addMessageListener(bridge, List.of(new ChannelTopic(ChatEventBridge.CHANNEL),
                new ChannelTopic(ChatEventBridge.TYPING_CHANNEL)));
        return container;
    }
}
