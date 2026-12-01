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
        if (name == null || name.isEmpty()) return false;
        int segmentStart = 0;
        for (int i = 0; i <= name.length(); i++) {
            if (i == name.length() || name.charAt(i) == '/') {
                int length = i - segmentStart;
                if (length == 0 || (length == 1 && name.charAt(segmentStart) == '.')
                        || (length == 2 && name.charAt(segmentStart) == '.' && name.charAt(segmentStart + 1) == '.')) {
                    return false;
                }
                segmentStart = i + 1;
            } else {
                char value = name.charAt(i);
                // A single pass also rejects line terminators that a regex dot would skip.
                if (value == '\\' || value == '?' || value == '#' || value == '%'
                        || Character.isISOControl(value) || value == '\u2028' || value == '\u2029') {
                    return false;
                }
            }
        }
        return true;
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
