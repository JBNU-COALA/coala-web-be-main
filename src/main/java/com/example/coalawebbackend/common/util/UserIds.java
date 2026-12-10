package com.example.coalawebbackend.common.util;

public final class UserIds {
    private UserIds() {}

    /** Authenticated principal to numeric id; anonymous or malformed principals yield null. */
    public static Long parseOrNull(String userId) {
        if (userId == null || userId.isBlank()) {
            return null;
        }
        try {
            return Long.parseLong(userId);
        } catch (NumberFormatException ignored) {
            return null;
        }
    }
}
