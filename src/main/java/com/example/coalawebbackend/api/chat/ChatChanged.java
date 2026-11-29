package com.example.coalawebbackend.api.chat;

/** Only an invalidation hint: authoritative messages and permissions are always read from the DB. */
public record ChatChanged(String roomId) {}
