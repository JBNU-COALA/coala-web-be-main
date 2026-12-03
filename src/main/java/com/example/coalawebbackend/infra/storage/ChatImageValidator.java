package com.example.coalawebbackend.infra.storage;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.nio.charset.StandardCharsets;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;

@Component @RequiredArgsConstructor
public class ChatImageValidator {
    private final FileStorageProperties properties;
    public void validate(MultipartFile file) {
        if (file == null || file.isEmpty() || file.getSize() > properties.getMaxFileSize()
                || file.getOriginalFilename() != null && file.getOriginalFilename().length() > 255)
            throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        String type = file.getContentType() == null ? "" : file.getContentType().toLowerCase(java.util.Locale.ROOT);
        if (!properties.getAllowedImageTypes().contains(type)) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        try (var input = file.getInputStream()) {
            byte[] header = input.readNBytes(12);
            String ascii = new String(header, StandardCharsets.US_ASCII);
            boolean valid = switch (type) {
                case "image/png" -> header.length >= 8 && java.util.Arrays.equals(java.util.Arrays.copyOf(header, 8),
                        new byte[]{(byte)137, 80, 78, 71, 13, 10, 26, 10});
                case "image/jpeg" -> header.length >= 3 && header[0] == (byte)255 && header[1] == (byte)216 && header[2] == (byte)255;
                case "image/gif" -> ascii.startsWith("GIF87a") || ascii.startsWith("GIF89a");
                case "image/webp" -> header.length == 12 && ascii.startsWith("RIFF") && ascii.endsWith("WEBP");
                default -> false;
            };
            if (!valid) throw new CustomException(ErrorCode.INVALID_ATTACHMENT);
        } catch (java.io.IOException error) { throw new CustomException(ErrorCode.INVALID_ATTACHMENT); }
    }
}
