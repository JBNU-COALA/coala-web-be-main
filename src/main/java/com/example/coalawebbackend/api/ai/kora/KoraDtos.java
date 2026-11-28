package com.example.coalawebbackend.api.ai.kora;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.List;

public final class KoraDtos {
    private KoraDtos() {}

    public record ChatRequest(@NotBlank @Size(max = 4000) String message) {}
    public record Source(Long id, String title, String category, String date, String meta, boolean bookmarked) {}
    public record Message(String role, String content, List<Source> sources, List<String> tools) {}
    public record Conversation(List<Message> messages) {}
    public record Status(boolean configured, String model) {}
    public record BookmarkResult(Long articleId, boolean bookmarked) {}
    public record Run(String id, String model, int modelCalls, int toolCalls, long tokens, long elapsedMs) {}
    public record ChatResponse(Message message, Run run) {}
}
