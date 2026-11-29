package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.net.URI;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.Map;

/** Persist only a ready, bounded, same-origin Kubernetes instance response. */
public final class EducationInstanceContract {
    private EducationInstanceContract() {}
    public record Validated(Map<String, Object> details, LocalDateTime expiry) {}
    public static Validated validate(String challengeId, Object supplied) {
        try {
            if (!(supplied instanceof Map<?, ?> data) || !challengeId.equals(data.get("challenge_id"))
                    || !Boolean.FALSE.equals(data.get("dry_run")) || !Boolean.TRUE.equals(data.get("ready"))
                    || !"kubernetes-gvisor".equals(data.get("runtime"))) throw new IllegalArgumentException();
            String id = (String) data.get("id"), kind = (String) data.get("kind"), address = (String) data.get("connection_url");
            if (id == null || !id.matches("ctf-[a-f0-9]{32}") || !("http".equals(kind) || "tcp".equals(kind))) throw new IllegalArgumentException();
            var uri = URI.create(address);
            if (!"https".equals(uri.getScheme()) || !"coala.jbnu.ac.kr".equals(uri.getHost()) || uri.getPort() != -1
                    || uri.getRawUserInfo() != null || uri.getRawQuery() != null || uri.getRawFragment() != null
                    || !uri.getRawPath().matches("/ctf/container/" + id + "\\.[a-f0-9]{64}/")) throw new IllegalArgumentException();
            var expiry = LocalDateTime.parse((String) data.get("expires_at"), DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
            var now = LocalDateTime.now(ZoneOffset.UTC);
            if (!expiry.isAfter(now) || expiry.isAfter(now.plusHours(2))) throw new IllegalArgumentException();
            return new Validated(EducationCatalogService.map("id", id, "challenge_id", challengeId, "host", "", "port", 0,
                    "kind", kind, "url", address, "connection_url", address, "expires_at", data.get("expires_at"),
                    "ready", true, "runtime", "kubernetes-gvisor", "dry_run", false), expiry);
        } catch (RuntimeException error) { throw new CustomException(ErrorCode.EDUCATION_RUNTIME_UNAVAILABLE); }
    }
}
