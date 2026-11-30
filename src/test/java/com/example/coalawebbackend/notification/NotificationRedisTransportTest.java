package com.example.coalawebbackend.notification;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.notification.realtime.*;
import com.example.coalawebbackend.api.notification.service.NotificationWriter;
import java.net.ServerSocket;
import java.nio.file.Path;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIf;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;

/** Uses only an explicitly supplied disposable test Redis, never application Redis configuration. */
@EnabledIf("available")
class NotificationRedisTransportTest {
    @TempDir Path temporary;

    static boolean available() {
        return System.getenv("CHAT_REDIS_TEST_EXECUTABLE") != null || System.getenv("CHAT_REDIS_TEST_PORT") != null;
    }

    @Test void separatePodsReceiveTheSameNotificationSignal() throws Exception {
        int port;
        Process process = null;
        if (System.getenv("CHAT_REDIS_TEST_EXECUTABLE") != null) {
            try (var reservation = new ServerSocket(0)) { port = reservation.getLocalPort(); }
            process = new ProcessBuilder(System.getenv("CHAT_REDIS_TEST_EXECUTABLE"), "--bind", "127.0.0.1",
                    "--port", Integer.toString(port), "--save", "", "--appendonly", "no", "--dir", temporary.toString())
                    .redirectErrorStream(true).redirectOutput(temporary.resolve("redis.log").toFile()).start();
        } else {
            port = Integer.parseInt(System.getenv("CHAT_REDIS_TEST_PORT"));
            assertThat(port).isBetween(1, 65535);
        }
        LettuceConnectionFactory factory = new LettuceConnectionFactory("127.0.0.1", port);
        RedisMessageListenerContainer podA = new RedisMessageListenerContainer();
        RedisMessageListenerContainer podB = new RedisMessageListenerContainer();
        var executor = new ThreadPoolTaskExecutor();
        executor.setCorePoolSize(2); executor.initialize();
        try {
            factory.afterPropertiesSet();
            factory.start();
            StringRedisTemplate redis = new StringRedisTemplate(factory);
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(10);
            boolean ready = false;
            while (System.nanoTime() < deadline && !ready) {
                try (var connection = factory.getConnection()) { ready = "PONG".equals(connection.ping()); }
                catch (Exception ignored) { Thread.sleep(50); }
            }
            assertThat(ready).isTrue();
            var streamsA = mock(NotificationStream.class);
            var streamsB = mock(NotificationStream.class);
            var configA = new NotificationRealtimeConfig(redis, streamsA) {
                @Override public ThreadPoolTaskExecutor notificationEventsExecutor() { return executor; }
            };
            var configB = new NotificationRealtimeConfig(redis, streamsB) {
                @Override public ThreadPoolTaskExecutor notificationEventsExecutor() { return executor; }
            };
            CountDownLatch received = new CountDownLatch(2);
            doAnswer(call -> { received.countDown(); return null; }).when(streamsA).changed(42L);
            doAnswer(call -> { received.countDown(); return null; }).when(streamsB).changed(42L);
            podA = configA.notificationRedisListener(factory); podA.afterPropertiesSet(); podA.start();
            podB = configB.notificationRedisListener(factory); podB.afterPropertiesSet(); podB.start();
            configA.committed(new NotificationWriter.Changed(42L));
            assertThat(received.await(5, TimeUnit.SECONDS)).isTrue();
            verify(streamsA).changed(42L); verify(streamsB).changed(42L);
            var judged = new CountDownLatch(2);
            doAnswer(call -> { judged.countDown(); return null; }).when(streamsA).judgeProgress(42L);
            doAnswer(call -> { judged.countDown(); return null; }).when(streamsB).judgeProgress(42L);
            configA.judgeCommitted(new JudgeProgressSignal(42L));
            assertThat(judged.await(5, TimeUnit.SECONDS)).isTrue();
        } finally {
            podA.destroy(); podB.destroy(); executor.shutdown(); factory.destroy();
            if (process != null) {
                process.destroy();
                if (!process.waitFor(5, TimeUnit.SECONDS)) process.destroyForcibly();
            }
        }
    }
}
