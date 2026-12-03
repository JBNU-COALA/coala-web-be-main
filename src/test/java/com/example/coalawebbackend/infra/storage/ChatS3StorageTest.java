package com.example.coalawebbackend.infra.storage;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.common.exception.CustomException;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.util.concurrent.ConcurrentHashMap;
import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockMultipartFile;

class ChatS3StorageTest {
    @Test void privateObjectsRoundTripThroughS3AndCollectedObjectsRemainProtected() throws Exception {
        var objects = new ConcurrentHashMap<String, byte[]>();
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", exchange -> {
            String path = exchange.getRequestURI().getPath();
            try {
                switch (exchange.getRequestMethod()) {
                    case "PUT" -> {
                        objects.put(path, exchange.getRequestBody().readAllBytes());
                        exchange.getResponseHeaders().set("ETag", "\"0123456789abcdef0123456789abcdef\"");
                        exchange.sendResponseHeaders(200, -1);
                    }
                    case "GET" -> {
                        var body = objects.get(path);
                        exchange.sendResponseHeaders(200, body.length); exchange.getResponseBody().write(body);
                    }
                    case "HEAD" -> {
                        exchange.getResponseHeaders().set("Last-Modified", "Wed, 02 Dec 2026 00:00:00 GMT");
                        exchange.getResponseHeaders().set("Content-Type", "image/png");
                        exchange.getResponseHeaders().set("Content-Length", String.valueOf(objects.get(path).length));
                        exchange.getResponseHeaders().set("ETag", "\"0123456789abcdef0123456789abcdef\"");
                        exchange.sendResponseHeaders(200, -1);
                    }
                    case "DELETE" -> { objects.remove(path); exchange.sendResponseHeaders(204, -1); }
                    default -> exchange.sendResponseHeaders(400, -1);
                }
            } finally { exchange.close(); }
        });
        server.start();
        try {
            var storage = new CollectedObjectStorage("http://127.0.0.1:" + server.getAddress().getPort(),
                    "test-access", "test-secret-1234567890", "test-bucket", "garage");
            byte[] bytes = new byte[]{(byte)137,80,78,71,13,10,26,10};
            var stored = storage.storeChatImage(new MockMultipartFile("file", "one.png", "image/png", bytes), "one.png");
            assertThat(stored.storagePath()).startsWith("s3:chat/").endsWith(".png");
            assertThat(storage.exists(stored.storagePath())).isTrue();
            try (var input = storage.load(stored.storagePath()).getInputStream()) { assertThat(input.readAllBytes()).isEqualTo(bytes); }
            assertThat(objects.values()).hasSize(1);
            storage.deleteChatImage(stored.storagePath());
            assertThat(objects).isEmpty();
            assertThatThrownBy(() -> storage.deleteChatImage("s3:objects/aa/" + "a".repeat(64) + ".png")).isInstanceOf(CustomException.class);
            assertThatThrownBy(() -> storage.load("s3:chat/../../other.png")).isInstanceOf(CustomException.class);
        } finally { server.stop(0); }
    }
    @Test void chatUsesS3WhileExistingPublicUploadsKeepTheirStorageRoute() {
        var local = mock(LocalFileStorage.class);
        var collected = mock(CollectedObjectStorage.class);
        var routed = new RoutedFileStorage(local, collected);
        var file = new MockMultipartFile("file", "one.png", "image/png", new byte[]{1});
        when(local.sanitizeOriginalName("one.png")).thenReturn("one.png");
        routed.storeChatImage(file);
        verify(collected).storeChatImage(file, "one.png");
        verify(local, never()).store(any(), any());
        routed.delete("s3:objects/aa/" + "a".repeat(64) + ".png");
        verify(collected, never()).deleteChatImage(any());
    }
}
