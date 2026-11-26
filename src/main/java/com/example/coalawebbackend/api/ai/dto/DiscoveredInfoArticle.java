package com.example.coalawebbackend.api.ai.dto;

public record DiscoveredInfoArticle(
        String filter,
        String tag,
        String title,
        String meta,
        String sourceDate,
        String content,
        String sourceUrl,
        String imageUrl,
        String deadline,
        String labName
) {
}
