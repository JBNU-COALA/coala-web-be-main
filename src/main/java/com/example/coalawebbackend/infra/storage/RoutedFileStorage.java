package com.example.coalawebbackend.infra.storage;

import com.example.coalawebbackend.domain.attachment.entity.FileCategory;
import lombok.RequiredArgsConstructor;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Primary;
import org.springframework.core.io.Resource;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;

/** Existing uploads stay local; content-addressed collected objects use the private S3 bucket. */
@Primary
@Component
@RequiredArgsConstructor
@ConditionalOnProperty(name = "app.s3.enabled", havingValue = "true")
public class RoutedFileStorage implements FileStorage {
    private final LocalFileStorage local;
    private final CollectedObjectStorage collected;
    @Override public StoredFile store(MultipartFile file, FileCategory category) { return local.store(file, category); }
    @Override public StoredFile storeChatImage(MultipartFile file) {
        local.validate(file, FileCategory.IMAGE);
        return collected.storeChatImage(file, local.sanitizeOriginalName(file.getOriginalFilename()));
    }
    @Override public Resource load(String path) { return path.startsWith("s3:") ? collected.load(path) : local.load(path); }
    @Override public boolean exists(String path) { return path.startsWith("s3:") ? collected.exists(path) : local.exists(path); }
    @Override public void delete(String path) {
        // Several articles can reference the same immutable S3 object. Attachment cleanup must not delete it.
        if (path.startsWith("s3:chat/")) collected.deleteChatImage(path);
        else if (!path.startsWith("s3:")) { local.delete(path); }
    }
}
