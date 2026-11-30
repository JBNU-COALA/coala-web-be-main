package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.net.URI;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Private signed bridge; Coala JWTs and answer hashes never leave this backend. */
@Component
public class EducationRuntime {
    private final EducationJson json;
    private final String url;
    private final String key;
    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5))
            .followRedirects(HttpClient.Redirect.NEVER).build();
    public EducationRuntime(EducationJson json, @Value("${app.education.runtime-url:}") String url,
                            @Value("${app.education.runtime-key:}") String key) {
        this.json = json; this.url = url; this.key = key;
    }
    public Map<String, Object> call(String operation, long userId, String challengeId, Map<String, Object> extra) {
        try { return json.object(new String(send(operation, userId, challengeId, extra), StandardCharsets.UTF_8)); }
        catch (RuntimeException error) { throw unavailable(); }
    }
    public byte[] file(String challengeId, String name) { return send("file", 0, challengeId, Map.of("name", name)); }
    public boolean configured() { return !url.isBlank() && key.length() >= 32; }
    private byte[] send(String operation, long userId, String challengeId, Map<String, Object> extra) {
        if (url.isBlank() || key.length() < 32) throw unavailable();
        try {
            var request = signedRequest(operation, userId, challengeId, extra);
            var response = client.send(request, HttpResponse.BodyHandlers.ofByteArray());
            if (response.statusCode() != 200 || response.body().length > 52428800) throw unavailable();
            return response.body();
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt(); throw unavailable();
        } catch (Exception error) { throw unavailable(); }
    }
    private HttpRequest signedRequest(String operation, long userId, String challengeId, Map<String, Object> extra) throws Exception {
        var payload = new LinkedHashMap<String, Object>(extra);
        payload.put("operation", operation); payload.put("userId", userId); payload.put("challengeId", challengeId);
        byte[] body = json.write(payload).getBytes(StandardCharsets.UTF_8);
        String timestamp = Long.toString(Instant.now().getEpochSecond());
        String nonce = UUID.randomUUID().toString();
        var mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(key.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        mac.update((timestamp + "\n" + nonce + "\n").getBytes(StandardCharsets.UTF_8));
        String signature = HexFormat.of().formatHex(mac.doFinal(body));
        return HttpRequest.newBuilder(URI.create(url.replaceAll("/+$", "") + "/coala/runtime"))
                .timeout(Duration.ofSeconds("health".equals(operation) ? 5 : 120)).header("Content-Type", "application/json")
                .header("X-Coala-Time", timestamp).header("X-Coala-Nonce", nonce)
                .header("X-Coala-Signature", signature).POST(HttpRequest.BodyPublishers.ofByteArray(body)).build();
    }
    /** NDJSON runtimes report completed cases; legacy JSON runtimes still return a final verdict. */
    public Map<String, Object> callProgress(long userId, String challengeId, Map<String, Object> extra,
                                          java.util.function.IntConsumer progress) {
        if (!configured()) throw unavailable();
        try {
            var payload = new LinkedHashMap<String, Object>(extra);
            payload.put("progressProtocol", "ndjson-v1");
            var request = signedRequest("submit", userId, challengeId, payload);
            class Lines implements java.util.concurrent.Flow.Subscriber<String> {
                Map<String, Object> result;
                int frames;
                public void onSubscribe(java.util.concurrent.Flow.Subscription subscription) { subscription.request(Long.MAX_VALUE); }
                public void onNext(String line) {
                    if (line.isBlank()) return;
                    if (++frames > 100 || line.length() > 16384) throw new IllegalStateException("Invalid judge stream");
                    var event = json.object(line);
                    if (result != null) throw new IllegalStateException("Event after final verdict");
                    if ("progress".equals(event.get("type"))) {
                        Object count = event.get("completedCases");
                        if (!(count instanceof Number n) || n.doubleValue() != n.intValue()) throw new IllegalStateException("Invalid progress");
                        progress.accept(n.intValue());
                    } else if ("result".equals(event.get("type"))) result = event;
                    else throw new IllegalStateException("Invalid judge event");
                }
                public void onError(Throwable error) {}
                public void onComplete() {}
            }
            var lines = new Lines();
            HttpResponse.BodyHandler<Map<String, Object>> handler = info -> {
                if (info.headers().firstValue("Content-Type").orElse("").contains("application/x-ndjson"))
                    return HttpResponse.BodySubscribers.fromLineSubscriber(lines, subscriber -> {
                        if (subscriber.result == null) throw new IllegalStateException("Missing final verdict");
                        return subscriber.result;
                    }, StandardCharsets.UTF_8, "\n");
                return HttpResponse.BodySubscribers.mapping(HttpResponse.BodySubscribers.ofString(StandardCharsets.UTF_8), json::object);
            };
            var future = client.sendAsync(request, handler);
            HttpResponse<Map<String, Object>> response;
            try { response = future.get(120, java.util.concurrent.TimeUnit.SECONDS); }
            finally { if (!future.isDone()) future.cancel(true); }
            if (response.statusCode() != 200) throw unavailable();
            return response.body();
        } catch (InterruptedException error) { Thread.currentThread().interrupt(); throw unavailable(); }
        catch (Exception error) { throw unavailable(); }
    }
    private CustomException unavailable() { return new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE); }
}
