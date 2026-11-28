package com.example.coalawebbackend.infra.storage;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import io.minio.GetObjectArgs;
import io.minio.MinioClient;
import io.minio.StatObjectArgs;
import java.io.InputStream;
import java.util.concurrent.TimeUnit;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.io.AbstractResource;
import org.springframework.core.io.Resource;
import org.springframework.stereotype.Component;

@Component
@ConditionalOnProperty(name = "app.s3.enabled", havingValue = "true")
public class CollectedObjectStorage {
    private final MinioClient client;
    private final String bucket;

    public CollectedObjectStorage(@Value("${app.s3.endpoint}") String endpoint,
            @Value("${app.s3.access-key}") String accessKey,
            @Value("${app.s3.secret-key}") String secretKey,
            @Value("${app.s3.bucket:coala-collected}") String bucket,
            @Value("${app.s3.region:garage}") String region) {
        this.bucket = bucket;
        client = MinioClient.builder().endpoint(endpoint).credentials(accessKey, secretKey).region(region)
                .httpClient(new okhttp3.OkHttpClient.Builder().connectTimeout(5, TimeUnit.SECONDS)
                        .readTimeout(30, TimeUnit.SECONDS).build()).build();
    }

    private String key(String path) {
        if (path == null || !path.matches("s3:objects/[a-f0-9]{2}/[a-f0-9]{64}\\.(jpg|png|webp|pdf)")) {
            throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        }
        return path.substring(3);
    }

    public boolean exists(String path) {
        String objectKey = key(path);
        try {
            client.statObject(StatObjectArgs.builder().bucket(bucket).object(objectKey).build());
            return true;
        } catch (Exception exception) { return false; }
    }

    public Resource load(String path) {
        String objectKey = key(path);
        return new AbstractResource() {
            @Override public String getDescription() { return "Collected object " + objectKey; }
            @Override public InputStream getInputStream() throws java.io.IOException {
                try {
                    return client.getObject(GetObjectArgs.builder().bucket(bucket).object(objectKey).build());
                } catch (Exception exception) { throw new java.io.IOException("Cannot load collected object", exception); }
            }
        };
    }
}
