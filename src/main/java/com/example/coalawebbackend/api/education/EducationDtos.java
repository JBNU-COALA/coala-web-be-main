package com.example.coalawebbackend.api.education;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.util.List;

public final class EducationDtos {
    private EducationDtos() {}

    public record SubjectInput(
            @NotBlank @Pattern(regexp = "[a-z][a-z0-9-]{1,39}") String id,
            @NotBlank @Size(max = 100) String name,
            @NotNull @Size(max = 500) String topics, @Min(0) @Max(10000) int sortOrder,
            boolean published, Long version) {}

    public record Week(
            @NotBlank @Pattern(regexp = "[a-zA-Z0-9_-]{1,80}") String id,
            @NotBlank @Size(max = 150) String title,
            @NotNull @Size(max = 30) List<@NotBlank @Size(max = 1000) String> goals,
            @NotNull @Size(max = 30) List<@NotBlank @Size(max = 100) String> tools,
            @NotNull @Size(max = 100) List<@NotBlank @Size(max = 80) String> challenges,
            @Size(max = 10000) String homework) {}

    public record CourseInput(
            @NotBlank @Pattern(regexp = "[a-z][a-z0-9-]{1,79}") String id,
            @NotBlank @Size(max = 40) String subjectId,
            @NotBlank @Pattern(regexp = "[a-z][a-z0-9-]{1,59}") String slug,
            @NotBlank @Size(max = 150) String title,
            @NotNull @Size(max = 1000) String description,
            @NotNull @Size(max = 100000) String content,
            @NotBlank @Size(max = 30) String level,
            @NotBlank @Pattern(regexp = "TRACK|GUIDE|COURSE") String kind,
            @NotNull @Size(max = 100) List<@Valid Week> weeks,
            @Min(0) @Max(10000) int sortOrder, boolean published, Long version) {}

    public record FileData(@NotBlank @Size(max = 250) String name, @Min(0) @Max(52428800) long size,
                           @NotBlank @Size(max = 500) String url) {}
    public record InstanceSpec(boolean required, @Min(1) @Max(65535) Integer port,
                               @Pattern(regexp = "http|tcp") String kind,
                               @JsonProperty("ttl_minutes") @Min(1) @Max(120) Integer ttlMinutes) {}
    public record ChallengeData(
            @NotBlank @Pattern(regexp = "[a-z][a-z0-9-]{1,79}") String id,
            @NotBlank @Size(max = 150) String title,
            @NotBlank @Pattern(regexp = "crypto|misc|forensics|rev|web|pwn") String category,
            @NotBlank @Pattern(regexp = "easy|medium|hard") String difficulty,
            @Min(1) @Max(100000) int points,
            @NotBlank @Pattern(regexp = "static|dynamic") String type,
            @NotNull @Size(max = 30000) String description,
            @NotBlank @Size(max = 80) String author,
            @NotNull @Size(max = 20) List<@NotBlank @Size(max = 2000) String> hints,
            @NotNull @Size(max = 30) List<@Valid FileData> files,
            @NotNull @Valid InstanceSpec instance,
            @JsonProperty(access = JsonProperty.Access.WRITE_ONLY) @Size(max = 500) String source,
            @JsonProperty(access = JsonProperty.Access.WRITE_ONLY) @Size(max = 80) String license) {}
    public record ChallengeInput(@NotNull @Valid ChallengeData challenge,
                                  @Size(max = 4096) String answer, boolean published, Long version) {}
    public record ImportBundle(@NotNull @Size(max = 100) List<@Valid SubjectInput> subjects,
                               @NotNull @Size(max = 2000) List<@Valid ChallengeInput> challenges,
                               @NotNull @Size(max = 500) List<@Valid CourseInput> courses) {}
    public record Submission(@JsonProperty("challenge_id") @NotBlank @Size(max = 80) String challengeId,
                             @NotBlank @Size(max = 4096) String flag) {}
    public record ProgressInput(boolean completed) {}
}
