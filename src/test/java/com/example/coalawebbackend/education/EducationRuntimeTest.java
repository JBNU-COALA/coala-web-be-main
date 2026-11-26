package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.education.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.*;

class EducationRuntimeTest {
    HttpServer server;
    final String key = "test-only-runtime-key-at-least-32-characters";
    @BeforeEach void setup() throws Exception { server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0); }
    @AfterEach void stop() { server.stop(0); }
    EducationRuntime client() { return new EducationRuntime(new EducationJson(), "http://127.0.0.1:" + server.getAddress().getPort(), key); }
    @Test void signsExactRequestBytesWithoutForwardingCoalaAuthentication() throws Exception {
        var valid = new AtomicBoolean();
        server.createContext("/coala/runtime", exchange -> {
            try {
                byte[] body = exchange.getRequestBody().readAllBytes();
                var headers = exchange.getRequestHeaders();
                String stamp = headers.getFirst("X-Coala-Time"), nonce = headers.getFirst("X-Coala-Nonce");
                var mac = Mac.getInstance("HmacSHA256"); mac.init(new SecretKeySpec(key.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
                mac.update((stamp + "\n" + nonce + "\n").getBytes(StandardCharsets.UTF_8));
                String expected = HexFormat.of().formatHex(mac.doFinal(body));
                var payload = new EducationJson().object(new String(body, StandardCharsets.UTF_8));
                valid.set(expected.equals(headers.getFirst("X-Coala-Signature")) && headers.getFirst("Authorization") == null
                        && payload.get("challengeId").equals("web-test") && payload.get("flag").equals("test-only"));
                byte[] reply = "{\"correct\":true}".getBytes(StandardCharsets.UTF_8); exchange.sendResponseHeaders(200, reply.length); exchange.getResponseBody().write(reply);
            } catch (Exception failure) { exchange.sendResponseHeaders(500, -1); } finally { exchange.close(); }
        });
        server.start();
        assertThat(client().call("verify", 42, "web-test", Map.of("flag", "test-only")).get("correct")).isEqualTo(true);
        assertThat(valid).isTrue();
    }
    @Test void failsClosedWhenTheRuntimeIsUnconfigured() {
        assertThatThrownBy(() -> new EducationRuntime(new EducationJson(), "", "").call("launch", 42, "test", Map.of())).isInstanceOf(CustomException.class);
    }
    @Test void doesNotReturnUpstreamErrorsAsGradingResults() {
        server.createContext("/coala/runtime", exchange -> { exchange.sendResponseHeaders(503, -1); exchange.close(); }); server.start();
        assertThatThrownBy(() -> client().call("verify", 42, "test", Map.of("flag", "test-only"))).isInstanceOf(CustomException.class);
    }
    @Test void rejectsMalformedSuccessfulResponses() {
        server.createContext("/coala/runtime", exchange -> { byte[] body = "not-json".getBytes(StandardCharsets.UTF_8); exchange.sendResponseHeaders(200, body.length); exchange.getResponseBody().write(body); exchange.close(); }); server.start();
        assertThatThrownBy(() -> client().call("verify", 42, "test", Map.of("flag", "test-only"))).isInstanceOf(CustomException.class);
    }
}
