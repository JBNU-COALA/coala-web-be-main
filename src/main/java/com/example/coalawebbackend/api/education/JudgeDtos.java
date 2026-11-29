package com.example.coalawebbackend.api.education;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.util.List;

public final class JudgeDtos {
    private JudgeDtos() {}
    public record Case(@NotNull @Size(max = 32768) String input, @NotNull @Size(max = 32768) String output) {}
    public record ProblemInput(@NotBlank @Size(max = 150) String title,
            @NotBlank @Size(max = 40000) String statement,
            @NotNull @Size(min = 1, max = 5) List<@Valid Case> samples,
            @NotNull @Size(min = 1, max = 20) List<@Valid Case> tests, boolean published, Long version) {}
    public record Submission(@NotBlank @Pattern(regexp = "[a-z0-9][a-z0-9-]{0,79}") String problemId,
            @Pattern(regexp = "python|cpp17") @NotNull String language,
            @NotBlank @Size(max = 65536) String source) {}
}
