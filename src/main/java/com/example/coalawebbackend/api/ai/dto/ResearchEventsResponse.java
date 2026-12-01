package com.example.coalawebbackend.api.ai.dto;

import java.time.Instant;
import java.util.List;
import java.util.Map;

public record ResearchEventsResponse(List<Event> events, long nextAfter) {
    // Only documented, scalar progress fields are projected into data by the service.
    public record Event(long seq, Instant at, String kind, Map<String, Object> data) {}
}
