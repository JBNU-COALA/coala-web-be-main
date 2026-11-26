package com.example.coalawebbackend.api.employment;

import jakarta.validation.constraints.*;

public final class EmploymentDtos {
    private EmploymentDtos() {}
    public record ReviewInput(
            @NotBlank @Size(max = 120) String company,
            @NotBlank @Size(max = 80) String industryId,
            @NotBlank @Size(max = 80) String roleId,
            @NotNull @Pattern(regexp = "ACCEPTED|REJECTED") String outcome,
            @NotNull @Pattern(regexp = "DOCUMENT|ASSIGNMENT|CODING|INTERVIEW|FINAL") String stage,
            @Min(2000) @Max(2100) int recruitmentYear,
            @NotBlank @Size(max = 150) String title,
            @NotBlank @Size(max = 30000) String content,
            Long version) {}
    public record OptionInput(
            @NotNull @Pattern(regexp = "INDUSTRY|ROLE") String kind,
            @NotBlank @Size(max = 100) String label,
            @Min(0) @Max(10000) int sortOrder, boolean published, Long version) {}
}
