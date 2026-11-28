package com.example.coalawebbackend.api.ai.kora;

import java.util.List;
import java.util.Map;

final class KoraToolDefinitions {
    private KoraToolDefinitions() {}

    static List<Map<String, Object>> tools(boolean responses) {
        return List.of(
                tool(responses, "search_info", "Search stored public notices, contests, labs and resources. Empty query lists newest items.",
                        Map.of("query", Map.of("type", "string", "maxLength", 100),
                                "category", Map.of("type", "string", "enum", List.of("all", "news", "contest", "lab", "resource"))),
                        List.of("query", "category")),
                tool(responses, "search_knowledge", "Search the grounded historical department corpus including poster OCR. Returns official source URLs and original dates; does not imply an event is currently open.",
                        Map.of("query", Map.of("type", "string", "maxLength", 100)), List.of("query")),
                tool(responses, "read_info", "Read a stored public article by its ID to check details before making a recommendation.",
                        Map.of("id", Map.of("type", "integer", "minimum", 1)), List.of("id")),
                tool(responses, "my_profile", "Read the authenticated user's academic profile and interests.", Map.of(), List.of()),
                tool(responses, "my_bookmarks", "Read the authenticated user's most recent saved articles.", Map.of(), List.of()));
    }

    private static Map<String, Object> tool(boolean responses, String name, String description,
            Map<String, Object> properties, List<String> required) {
        Map<String, Object> definition = Map.of("name", name, "description", description, "strict", true,
                "parameters", Map.of("type", "object", "properties", properties,
                        "required", required, "additionalProperties", false));
        if (!responses) { return Map.of("type", "function", "function", definition); }
        Map<String, Object> result = new java.util.LinkedHashMap<>(definition);
        result.put("type", "function");
        return result;
    }
}
