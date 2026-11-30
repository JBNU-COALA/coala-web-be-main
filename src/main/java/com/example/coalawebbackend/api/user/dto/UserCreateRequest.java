package com.example.coalawebbackend.api.user.dto;

import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.Gender;
import com.example.coalawebbackend.domain.user.entity.User;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.time.LocalDate;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class UserCreateRequest {

    @Valid
    @NotNull
    private SignupConsents consents;

    @NotBlank
    @Email
    @Pattern(
            regexp = "^[A-Za-z0-9._%+-]+@jbnu\\.ac\\.kr$",
            message = "전북대학교 이메일(@jbnu.ac.kr)만 사용할 수 있습니다.")
    @Size(max = 100)
    @Schema(example = "user@jbnu.ac.kr")
    private String email;

    @NotBlank
    @Size(min = 8, max = 64, message = "비밀번호는 8~64자여야 합니다.")
    @Schema(example = "P@ssw0rd!")
    private String password;

    @NotBlank
    @Size(max = 50)
    @Schema(example = "홍길동")
    private String name;

    @Size(max = 50)
    @Schema(example = "길동이")
    private String nickname;

    @JsonFormat(pattern = "yyyy-MM-dd")
    @Schema(example = "2000-01-01", type = "string", format = "date")
    private LocalDate birthDate;

    @NotNull
    @Schema(example = "MALE", description = "MALE / FEMALE / OTHER / PREFER_NOT_TO_SAY")
    private Gender gender;

    @Size(max = 100)
    @Schema(example = "컴퓨터인공지능학부", description = "학부/학과")
    private String department;

    @Size(max = 150)
    @Schema(example = "데이터마이닝연구실 : 송현제교수님", description = "소속 연구실")
    private String lab;

    @NotBlank
    @Pattern(regexp = "\\d{4,20}", message = "학번은 4~20자리 숫자여야 합니다.")
    @Schema(example = "202012345")
    private String studentId;

    @NotNull
    @Min(1)
    @Max(6)
    @Schema(example = "3")
    private Integer grade;

    @NotBlank
    @Size(max = 39)
    @Pattern(
            regexp = "^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$",
            message = "GitHub 아이디 형식이 올바르지 않습니다.")
    @Schema(example = "coala-dev")
    private String githubId;

    @Size(max = 255)
    @Pattern(
            regexp = "^$|^https://(www\\.)?linkedin\\.com/in/[A-Za-z0-9_-]+/?$",
            message = "LinkedIn 프로필 URL 형식이 올바르지 않습니다.")
    @Schema(example = "https://www.linkedin.com/in/coala-dev")
    private String linkedinUrl;

    @NotNull
    @Schema(example = "ENROLLED", description = "PROFESSOR / ASSISTANT / ENROLLED / ON_LEAVE / GRADUATED / GENERAL")
    private AcademicStatus academicStatus;

    public User toEntity(String encodedPassword) {
        return User.builder()
                .email(normalizeEmail())
                .password(encodedPassword)
                .name(name)
                .nickname(nickname)
                .birthDate(birthDate)
                .gender(gender)
                .department(normalizeDepartment())
                .lab(hasOptionalConsent() ? normalizeOptional(lab) : null)
                .studentId(studentId)
                .grade(grade)
                .githubId(githubId.trim())
                .linkedinUrl(hasOptionalConsent() ? normalizeOptional(linkedinUrl) : null)
                .academicStatus(academicStatus)
                .build();
    }

    private String normalizeDepartment() {
        return department == null || department.isBlank()
                ? "컴퓨터인공지능학부"
                : department.trim();
    }

    private boolean hasOptionalConsent() {
        return consents != null && Boolean.TRUE.equals(consents.optionalPrivacyAccepted());
    }

    private String normalizeEmail() {
        return email.trim().toLowerCase();
    }

    private String normalizeOptional(String value) {
        return value == null || value.isBlank()
                ? null
                : value.trim();
    }
}
