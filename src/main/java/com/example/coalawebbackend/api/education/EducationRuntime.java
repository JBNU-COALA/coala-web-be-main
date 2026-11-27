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
            var payload = new LinkedHashMap<String, Object>(extra);
            payload.put("operation", operation); payload.put("userId", userId); payload.put("challengeId", challengeId);
            byte[] body = json.write(payload).getBytes(StandardCharsets.UTF_8);
            String timestamp = Long.toString(Instant.now().getEpochSecond());
            String nonce = UUID.randomUUID().toString();
            var mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(key.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            mac.update((timestamp + "\n" + nonce + "\n").getBytes(StandardCharsets.UTF_8));
            String signature = HexFormat.of().formatHex(mac.doFinal(body));
            var request = HttpRequest.newBuilder(URI.create(url.replaceAll("/+$", "") + "/coala/runtime"))
                    .timeout(Duration.ofSeconds("health".equals(operation) ? 5 : 120)).header("Content-Type", "application/json")
                    .header("X-Coala-Time", timestamp).header("X-Coala-Nonce", nonce)
                    .header("X-Coala-Signature", signature).POST(HttpRequest.BodyPublishers.ofByteArray(body)).build();
            var response = client.send(request, HttpResponse.BodyHandlers.ofByteArray());
            if (response.statusCode() != 200 || response.body().length > 52428800) throw unavailable();
            return response.body();
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt(); throw unavailable();
        } catch (Exception error) { throw unavailable(); }
    }
    private CustomException unavailable() { return new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE); }
}
