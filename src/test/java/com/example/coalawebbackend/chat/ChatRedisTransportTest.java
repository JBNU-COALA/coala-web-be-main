package com.example.coalawebbackend.chat;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.chat.*;
import java.net.ServerSocket;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIf;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;

/** Uses only an explicitly supplied disposable test Redis, never application Redis configuration. */
@EnabledIf("available")
class ChatRedisTransportTest {
    @TempDir Path temporary;

    static boolean available() {
        return System.getenv("CHAT_REDIS_TEST_EXECUTABLE") != null || System.getenv("CHAT_REDIS_TEST_PORT") != null;
    }

    @Test void separatePodListenersReceiveTheSameCommitAndPresenceSurvivesOneDeviceDisconnect() throws Exception {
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
            String room = UUID.randomUUID().toString();
            ChatService service = mock(ChatService.class);
            when(service.memberIds(room)).thenReturn(List.of(1L, 2L));
            var socketA = mock(ChatWebSocketHandler.class);
            var socketB = mock(ChatWebSocketHandler.class);
            CountDownLatch received = new CountDownLatch(2);
            doAnswer(call -> { received.countDown(); return null; }).when(socketA).roomChanged(eq(room), anyList());
            doAnswer(call -> { received.countDown(); return null; }).when(socketB).roomChanged(eq(room), anyList());
            var bridgeA = new ChatEventBridge(redis, service, socketA);
            var bridgeB = new ChatEventBridge(redis, service, socketB);
            podA.setConnectionFactory(factory);
            podA.addMessageListener(bridgeA, new ChannelTopic(ChatEventBridge.CHANNEL));
            podA.addMessageListener(bridgeA, new ChannelTopic(ChatEventBridge.TYPING_CHANNEL));
            podA.afterPropertiesSet();
            podA.start();
            podB.setConnectionFactory(factory);
            podB.addMessageListener(bridgeB, new ChannelTopic(ChatEventBridge.CHANNEL));
            podB.addMessageListener(bridgeB, new ChannelTopic(ChatEventBridge.TYPING_CHANNEL));
            podB.afterPropertiesSet();
            podB.start();
            bridgeA.publish(new ChatChanged(room));
            assertThat(received.await(5, TimeUnit.SECONDS)).isTrue();
            verify(socketA).roomChanged(room, List.of(1L, 2L));
            verify(socketB).roomChanged(room, List.of(1L, 2L));

            CountDownLatch typingReceived = new CountDownLatch(2);
            doAnswer(call -> { typingReceived.countDown(); return null; }).when(socketA).typingChanged(any(), anyList());
            doAnswer(call -> { typingReceived.countDown(); return null; }).when(socketB).typingChanged(any(), anyList());
            ChatTyping typing = new ChatTyping(room, 1L, UUID.randomUUID().toString(), 1, true);
            bridgeA.publishTyping(typing);
            assertThat(typingReceived.await(5, TimeUnit.SECONDS)).isTrue();
            verify(socketA).typingChanged(typing, List.of(1L, 2L));
            verify(socketB).typingChanged(typing, List.of(1L, 2L));

            var presenceA = new ChatPresence(redis);
            var presenceB = new ChatPresence(redis);
            presenceA.touch(1L, "device-a");
            presenceB.touch(1L, "device-b");
            presenceA.remove(1L, "device-a");
            assertThat(presenceB.status(1L).online()).isTrue();
            presenceB.remove(1L, "device-b");
            assertThat(presenceA.status(1L).online()).isFalse();
            redis.opsForZSet().add("chat:presence:1", "dead-pod", System.currentTimeMillis() - 1);
            assertThat(presenceA.status(1L).online()).isFalse();
            presenceA.touch(1L, "new-device");
            assertThat(redis.opsForZSet().zCard("chat:presence:1")).isEqualTo(1);
        } finally {
            podA.destroy();
            podB.destroy();
            factory.destroy();
            if (process != null) {
                process.destroy();
                if (!process.waitFor(5, TimeUnit.SECONDS)) process.destroyForcibly();
            }
        }
    }
}
