package com.example.coalawebbackend.api.ai.dto;

import java.util.List;

public record DiscoveredInfoDocument(String generatedAt, Boolean backfill, List<DiscoveredInfoArticle> articles) {

    public boolean isBackfill() {
        return Boolean.TRUE.equals(backfill);
    }
}
