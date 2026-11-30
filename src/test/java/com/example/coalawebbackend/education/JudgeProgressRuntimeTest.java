package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.education.*;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import org.junit.jupiter.api.Test;

class JudgeProgressRuntimeTest {
    @Test void receivesProgressBeforeFinalResultAndKeepsLegacyJsonCompatible() throws Exception {
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        var received = new CountDownLatch(1);
        var allowFinish = new CountDownLatch(1);
        server.createContext("/coala/runtime", exchange -> {
            String request = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
            assertThat(request).contains("ndjson-v1");
            assertThat(exchange.getRequestHeaders().getFirst("X-Coala-Signature")).isNotBlank();
            exchange.getResponseHeaders().add("Content-Type", "application/x-ndjson");
            exchange.sendResponseHeaders(200, 0);
            try (var out = exchange.getResponseBody()) {
                out.write("{\"type\":\"progress\",\"completedCases\":1}\n".getBytes(StandardCharsets.UTF_8)); out.flush();
                try { if (!allowFinish.await(5, TimeUnit.SECONDS)) throw new IllegalStateException("No progress callback"); }
                catch (InterruptedException e) { Thread.currentThread().interrupt(); }
                out.write("{\"type\":\"result\",\"verdict\":\"ACCEPTED\"}\n".getBytes(StandardCharsets.UTF_8));
            }
        });
        server.start();
        try (var executor = Executors.newSingleThreadExecutor()) {
            var runtime = new JudgeRuntime(new EducationJson(), "http://127.0.0.1:" + server.getAddress().getPort(), "k".repeat(32));
            var task = executor.submit(() -> runtime.submitProgress(1, "sum", Map.of(), count -> {
                assertThat(count).isEqualTo(1); received.countDown();
            }));
            assertThat(received.await(3, TimeUnit.SECONDS)).isTrue();
            assertThat(task.isDone()).isFalse();
            allowFinish.countDown();
            assertThat(task.get(5, TimeUnit.SECONDS).get("verdict")).isEqualTo("ACCEPTED");
            server.removeContext("/coala/runtime");
            server.createContext("/coala/runtime", exchange -> {
                exchange.getRequestBody().readAllBytes();
                var body = "{\"verdict\":\"WRONG_ANSWER\"}".getBytes(StandardCharsets.UTF_8);
                exchange.getResponseHeaders().add("Content-Type", "application/json"); exchange.sendResponseHeaders(200, body.length);
                try (var out = exchange.getResponseBody()) { out.write(body); }
            });
            assertThat(runtime.submitProgress(1, "sum", Map.of(), count -> fail("Legacy runtime has no progress"))
                    .get("verdict")).isEqualTo("WRONG_ANSWER");
        } finally { allowFinish.countDown(); server.stop(0); }
    }
}
