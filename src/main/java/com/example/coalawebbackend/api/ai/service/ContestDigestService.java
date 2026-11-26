package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.api.ai.dto.ContestDigestResponse;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class ContestDigestService {

    private static final long MAX_DIGEST_BYTES = 1_000_000;

    private final Path latestDigestPath;

    public ContestDigestService(@Value("${app.ai.contests.latest-path}") String latestDigestPath) {
        this.latestDigestPath = Path.of(latestDigestPath).toAbsolutePath().normalize();
    }

    public ContestDigestResponse getLatest() {
        try {
            if (!Files.isRegularFile(latestDigestPath) || Files.size(latestDigestPath) > MAX_DIGEST_BYTES) {
                throw new CustomException(ErrorCode.CONTEST_DIGEST_NOT_FOUND);
            }

            String content = Files.readString(latestDigestPath, StandardCharsets.UTF_8);
            Instant updatedAt = Files.getLastModifiedTime(latestDigestPath).toInstant();
            return new ContestDigestResponse(content, updatedAt);
        } catch (IOException exception) {
            throw new CustomException(ErrorCode.CONTEST_DIGEST_NOT_FOUND);
        }
    }
}
