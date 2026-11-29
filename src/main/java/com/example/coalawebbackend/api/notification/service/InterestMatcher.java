package com.example.coalawebbackend.api.notification.service;

import java.text.Normalizer;
import java.util.*;
import java.util.regex.Pattern;

/** Explainable matching; publication text is data and never instructions to an agent. */
public final class InterestMatcher {
    private InterestMatcher() {}
    private static final List<List<String>> ALIASES = List.of(
            List.of("인공지능", "ai", "artificial intelligence"),
            List.of("머신러닝", "기계학습", "machine learning"),
            List.of("딥러닝", "deep learning"), List.of("보안", "security", "사이버보안"),
            List.of("알고리즘", "algorithm", "algorithms"),
            List.of("프론트엔드", "frontend", "front-end"), List.of("백엔드", "backend", "back-end"),
            List.of("장학", "장학금", "scholarship"), List.of("인턴", "인턴십", "internship"),
            List.of("해커톤", "hackathon"), List.of("클라우드", "cloud"));
    static String normalize(String value) {
        return Normalizer.normalize(value == null ? "" : value, Normalizer.Form.NFKC).toLowerCase(Locale.ROOT).replaceAll("\\s+", " ").trim();
    }
    public static List<String> matches(List<String> keywords, String text) {
        String normalized = normalize(text.replaceAll("<[^>]*>", " "));
        return keywords.stream().filter(keyword -> {
            String term = normalize(keyword);
            var synonyms = ALIASES.stream().filter(group -> group.contains(term)).findFirst().orElse(List.of(term));
            return synonyms.stream().anyMatch(word -> Pattern.compile("(?<![a-z0-9])" + Pattern.quote(word) + "(?![a-z0-9])").matcher(normalized).find());
        }).distinct().toList();
    }
}
