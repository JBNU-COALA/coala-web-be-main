package com.example.coalawebbackend.api.education;

import com.fasterxml.jackson.databind.JsonNode;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;

@Service
class JupyterGpuClient {
    static final Set<String> FINISHED = Set.of("SUCCEEDED", "FAILED_RUNTIME", "FAILED_ENV", "FAILED_OOM_CONFIRMED",
            "FAILED_OOM_SUSPECT", "TIMED_OUT", "CANCELLED", "KILLED_BY_ADMIN", "FAILED_SUBMISSION", "UPLOAD_FAILED");
    private final RestClient client;
    private final boolean configured;

    JupyterGpuClient(@Value("${JPU_GPU_KEY:}") String key) {
        String token = key.strip();
        configured = token.startsWith("jpk_") && !token.matches(".*\\s+.*");
        HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(6))
                .followRedirects(HttpClient.Redirect.NEVER).build();
        var requests = new JdkClientHttpRequestFactory(http);
        requests.setReadTimeout(Duration.ofSeconds(20));
        client = RestClient.builder().baseUrl("https://share.jedutools.io").requestFactory(requests)
                .defaultHeaders(headers -> {
                    if (configured) {
                        headers.setBearerAuth(token);
                    }
                    headers.setAccept(List.of(MediaType.APPLICATION_JSON));
                }).build();
    }

    record Tier(String id, String name) {}
    record Job(UUID id, String state, String tier, String message) {}
    record Output(String name, long size, String url) {}

    List<Tier> tiers() {
        if (!configured) {
            return List.of();
        }
        JsonNode result = retrieve(client.get().uri("/v1/tiers"));
        JsonNode rows = result.isArray() ? result : result.path("tiers");
        if (!rows.isArray()) {
            rows = result.path("items");
        }
        List<Tier> tiers = new ArrayList<>();
        for (JsonNode row : rows) {
            String id = row.isTextual() ? row.asText() : row.path("name").asText(
                    row.path("tier").asText(row.path("id").asText("")));
            if (id.matches("[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}")) {
                String model = row.path("gpu").path("model").asText("");
                tiers.add(new Tier(id, model.isBlank() ? id : id + " · " + model));
            }
        }
        return tiers;
    }

    Job submit(String name, String description, String tier, int timeout, String code) {
        var parts = new LinkedMultiValueMap<String, Object>();
        parts.add("artifact", new ByteArrayResource(archive(code)) {
            @Override
            public String getFilename() {
                return "notebook.zip";
            }
        });
        parts.add("name", name);
        parts.add("description", description);
        parts.add("tier", tier);
        parts.add("work_type", "training");
        parts.add("command", "python");
        parts.add("args", "[\"main.py\"]");
        parts.add("timeout_seconds", Integer.toString(timeout));
        parts.add("result_location", "private");
        JsonNode result = retrieve(client.post().uri("/v1/jobs").contentType(MediaType.MULTIPART_FORM_DATA).body(parts));
        try {
            return job(UUID.fromString(result.path("job_id").asText()), result);
        } catch (IllegalArgumentException failure) {
            throw new GpuFailure(HttpStatus.BAD_GATEWAY, "GPU 작업 번호를 받지 못했습니다. 작업이 제출됐는지 확인해주세요.");
        }
    }

    static byte[] archive(String code) {
        try (var buffer = new ByteArrayOutputStream()) {
            try (var zip = new ZipOutputStream(buffer, StandardCharsets.UTF_8)) {
                zip.putNextEntry(new ZipEntry("main.py"));
                zip.write(code.getBytes(StandardCharsets.UTF_8));
                zip.closeEntry();
            }
            return buffer.toByteArray();
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    Job job(UUID id) {
        return job(id, retrieve(client.get().uri("/v1/jobs/{id}", id)));
    }

    private static Job job(UUID id, JsonNode response) {
        return new Job(id, response.path("state").asText(""), response.path("tier").asText(""),
                response.path("last_error_message").asText(""));
    }

    void cancel(UUID id) {
        exchange(client.post().uri("/v1/jobs/{id}/cancel", id), false);
    }

    List<String> log(UUID id, String stream) {
        JsonNode response = retrieve(client.get().uri("/v1/jobs/{id}/log?stream={stream}&lines=100", id, stream));
        List<String> lines = new ArrayList<>();
        for (JsonNode line : response.path("lines")) {
            lines.add(line.asText(""));
        }
        return lines;
    }

    List<Output> outputs(UUID id) {
        List<Output> outputs = new ArrayList<>();
        JsonNode response = retrieve(client.get().uri("/v1/jobs/{id}/results", id));
        for (JsonNode row : response.path("objects")) {
            try {
                URI url = URI.create(row.path("url").asText(""));
                if ("https".equals(url.getScheme()) && url.getHost() != null && url.getUserInfo() == null) {
                    outputs.add(new Output(row.path("key").asText(""), row.path("size").asLong(), url.toASCIIString()));
                }
            } catch (IllegalArgumentException ignored) {
                // Individual malformed download links are omitted.
            }
        }
        return outputs;
    }

    private JsonNode retrieve(RestClient.RequestHeadersSpec<?> request) {
        return exchange(request, true);
    }

    private JsonNode exchange(RestClient.RequestHeadersSpec<?> request, boolean requireBody) {
        if (!configured) {
            throw new GpuFailure(HttpStatus.SERVICE_UNAVAILABLE, "운영 백엔드에 JPUShare 키가 연결되지 않았습니다.");
        }
        try {
            JsonNode response = request.retrieve().body(JsonNode.class);
            if (response == null && requireBody) {
                throw new GpuFailure(HttpStatus.BAD_GATEWAY, "JPUShare 응답을 받지 못했습니다.");
            }
            return response;
        } catch (RestClientResponseException failure) {
            throw switch (failure.getStatusCode().value()) {
                case 401, 403 -> new GpuFailure(HttpStatus.SERVICE_UNAVAILABLE, "JPUShare 키의 유효 기간, 권한 및 연구실 소속을 확인해주세요.");
                case 404 -> new GpuFailure(HttpStatus.NOT_FOUND, "JPUShare에 아직 해당 작업이나 결과가 없습니다.");
                case 400, 422 -> new GpuFailure(HttpStatus.BAD_REQUEST, "JPUShare가 작업 설정을 거절했습니다.");
                case 409 -> new GpuFailure(HttpStatus.CONFLICT, "현재 GPU 또는 작업 상태에서 요청을 처리할 수 없습니다.");
                case 429 -> new GpuFailure(HttpStatus.TOO_MANY_REQUESTS, "JPUShare 요청 한도에 도달했습니다. 잠시 뒤 다시 시도해주세요.");
                default -> new GpuFailure(HttpStatus.BAD_GATEWAY, "JPUShare에 연결하지 못했습니다.");
            };
        } catch (RestClientException failure) {
            throw new GpuFailure(HttpStatus.BAD_GATEWAY, "JPUShare 응답을 받지 못했습니다. 제출 중이었다면 다시 누르기 전에 상태를 확인해주세요.");
        }
    }

    static final class GpuFailure extends RuntimeException {
        final HttpStatus status;

        GpuFailure(HttpStatus status, String message) {
            super(message);
            this.status = status;
        }
    }
}
