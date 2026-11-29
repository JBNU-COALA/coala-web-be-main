package com.example.coalawebbackend.api.chat;

/** Ephemeral activity only. Never includes a message draft or creates a database row. */
public record ChatTyping(String roomId, Long userId, String connectionId, long sequence, boolean typing) {
    public static final int TTL_MILLIS = 5000;
}
