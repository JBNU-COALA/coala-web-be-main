package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;

import com.example.coalawebbackend.api.education.EducationInstanceContract;
import com.example.coalawebbackend.common.exception.CustomException;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;
import org.junit.jupiter.api.Test;

class EducationInstanceContractTest {
    static Map<String, Object> readyInstance() {
        String id = "ctf-" + "a".repeat(32), url = "https://coala.jbnu.ac.kr/ctf/container/" + id + "." + "b".repeat(64) + "/";
        return new LinkedHashMap<>(Map.of("id", id, "challenge_id", "dynamic-one", "kind", "http", "connection_url", url,
                "ready", true, "runtime", "kubernetes-gvisor", "dry_run", false,
                "expires_at", LocalDateTime.now(ZoneOffset.UTC).plusMinutes(30).format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"))));
    }
    @Test void acceptsOnlyReadyBoundedSameOriginInstances() {
        assertThat(EducationInstanceContract.validate("dynamic-one", readyInstance()).details().get("ready")).isEqualTo(true);
        for (var bad : List.of(Map.entry("ready", (Object) false), Map.entry("dry_run", (Object) true),
                Map.entry("runtime", (Object) "docker"), Map.entry("expires_at", (Object) "2099-01-01 00:00:00"),
                Map.entry("connection_url", (Object) "https://example.invalid/ctf/container/test/"))) {
            var response = readyInstance(); response.put(bad.getKey(), bad.getValue());
            assertThatThrownBy(() -> EducationInstanceContract.validate("dynamic-one", response)).isInstanceOf(CustomException.class);
        }
        assertThatThrownBy(() -> EducationInstanceContract.validate("other-problem", readyInstance())).isInstanceOf(CustomException.class);
    }
}
