package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.net.URI;
import java.net.http.*;
import java.time.Duration;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class JudgeRuntime {
    private final EducationRuntime runtime;
    private final String url;
    public JudgeRuntime(EducationJson json, @Value("${app.judge.runtime-url:}") String url,
            @Value("${app.judge.runtime-key:}") String key) {
        this.runtime = new EducationRuntime(json, url, key); this.url = url;
    }
    public boolean configured() { return runtime.configured(); }
    public Map<String, Object> run(long userId, String id, Map<String, Object> input) {
        return runtime.call("run", userId, id, input);
    }
    public Map<String, Object> submit(long userId, String id, Map<String, Object> input) {
        return runtime.call("submit", userId, id, input);
    }
    public Map<String, Object> submitProgress(long userId, String id, Map<String, Object> input, java.util.function.IntConsumer progress) {
        return runtime.callProgress(userId, id, input, progress);
    }
    public byte[] source() {
        if (!configured()) throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        try {
            var client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NEVER).build();
            var request = HttpRequest.newBuilder(URI.create(url.replaceAll("/+$", "") + "/coala/source.tar.gz"))
                    .timeout(Duration.ofSeconds(15)).GET().build();
            var reply = client.send(request, HttpResponse.BodyHandlers.ofInputStream());
            try (var body = reply.body()) {
                byte[] data = body.readNBytes(10 * 1024 * 1024 + 1);
                if (reply.statusCode() != 200 || data.length > 10 * 1024 * 1024) throw new IllegalStateException();
                return data;
            }
        } catch (InterruptedException error) {
            Thread.currentThread().interrupt(); throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE);
        } catch (Exception error) { throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE); }
    }
}
