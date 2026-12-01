package com.example.coalawebbackend.api.education;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.util.List;

public final class JudgeDtos {
    private JudgeDtos() {}
    public record Case(@NotNull @Size(max = 32768) String input, @NotNull @Size(max = 32768) String output) {}
    public record LearningInput(@Pattern(regexp = "[a-z0-9][a-z0-9-]{0,39}") String trackId,
            @Min(1) @Max(15) Integer level, @Size(max = 250) String goal,
            @Size(max = 2000) String hint, @Size(max = 8000) String explanation) {}
    public record ProblemInput(@NotBlank @Size(max = 150) String title,
            @NotBlank @Size(max = 40000) String statement,
            @NotNull @Size(min = 1, max = 5) List<@Valid Case> samples,
            @NotNull @Size(min = 1, max = 20) List<@Valid Case> tests, boolean published, Long version,
            @Valid LearningInput learning,
            @Size(max = 16) List<@NotNull @Pattern(regexp = "[a-z0-9][a-z0-9-]{0,39}") String> conceptIds) {}
    public record Submission(@NotBlank @Pattern(regexp = "[a-z0-9][a-z0-9-]{0,79}") String problemId,
            @Pattern(regexp = "python|cpp17") @NotNull String language,
            @NotBlank @Size(max = 65536) String source) {}
    public record Run(@NotBlank @Pattern(regexp = "[a-z0-9][a-z0-9-]{0,79}") String problemId,
            @Pattern(regexp = "python|cpp17") @NotNull String language,
            @NotBlank @Size(max = 65536) String source,
            @NotNull @Size(max = 32768) String input) {}
}
