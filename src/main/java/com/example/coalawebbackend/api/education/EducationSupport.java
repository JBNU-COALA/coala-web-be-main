package com.example.coalawebbackend.api.education;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

final class EducationSupport {
    private EducationSupport() {}
    static void require(boolean condition) { if (!condition) throw new CustomException(ErrorCode.VALIDATION_FAILED); }

    static boolean safeFileName(String name) {
        return !name.startsWith("/") && !name.matches(".*[\\\\?#%\\x00].*") && Arrays.stream(name.split("/", -1)).noneMatch(part -> part.isEmpty() || part.equals("..") || part.equals("."));
    }

    static String answerDigest(String value) {
        try { return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8))); }
        catch (Exception error) { throw new IllegalStateException(error); }
    }

    static Map<String, Object> map(Object... pairs) {
        var result = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) result.put((String) pairs[i], pairs[i + 1]);
        return result;
    }
}
