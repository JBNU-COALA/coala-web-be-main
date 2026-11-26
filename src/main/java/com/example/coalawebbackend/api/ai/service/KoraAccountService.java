package com.example.coalawebbackend.api.ai.service;

import com.example.coalawebbackend.domain.user.entity.AcademicStatus;
import com.example.coalawebbackend.domain.user.entity.Gender;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.entity.UserRole;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class KoraAccountService {

    static final String KORA_EMAIL = "kora-bot@coala.invalid";

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;

    @Transactional
    public User getOrCreate() {
        return userRepository.findByEmail(KORA_EMAIL).orElseGet(() -> userRepository.save(User.builder()
                .email(KORA_EMAIL)
                .password(passwordEncoder.encode(UUID.randomUUID().toString()))
                .name("코라")
                .nickname("코라")
                .githubId("coala-kora-bot")
                .department("컴퓨터인공지능학부")
                .studentId("KORA-BOT")
                .gender(Gender.PREFER_NOT_TO_SAY)
                .academicStatus(AcademicStatus.GENERAL)
                .verified(true)
                .role(UserRole.USER)
                .build()));
    }
}
