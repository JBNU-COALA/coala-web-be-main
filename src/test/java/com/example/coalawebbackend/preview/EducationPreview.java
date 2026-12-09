package com.example.coalawebbackend.preview;

import com.example.coalawebbackend.CoalaWebBackendApplication;
import com.example.coalawebbackend.api.education.*;
import com.example.coalawebbackend.api.user.dto.UserResponse;
import com.example.coalawebbackend.common.jwt.JwtTokenProvider;
import com.example.coalawebbackend.common.jwt.LogoutTokenStore;
import com.example.coalawebbackend.common.jwt.RefreshTokenStore;
import com.example.coalawebbackend.domain.education.EducationSubjectRepository;
import com.example.coalawebbackend.domain.employment.EmploymentOptionRepository;
import com.example.coalawebbackend.domain.user.entity.*;
import com.example.coalawebbackend.domain.user.repository.UserRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.file.*;
import java.util.*;
import javax.sql.DataSource;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.*;
import org.springframework.core.io.ClassPathResource;
import org.springframework.jdbc.datasource.init.ResourceDatabasePopulator;
import org.springframework.security.crypto.password.PasswordEncoder;

/** Explicit local-only launcher. Never included in the production jar. */
public class EducationPreview {
    public static void main(String[] args) throws Exception {
        Path seedKey = Path.of("build/education-seed-key.txt");
        if (Files.isRegularFile(seedKey)) System.setProperty("app.education.seed-key", Files.readString(seedKey).trim());
        String secret = UUID.randomUUID().toString() + UUID.randomUUID();
        var context = new SpringApplicationBuilder(CoalaWebBackendApplication.class, PreviewConfiguration.class).run(
                "--spring.config.location=classpath:/application-test.properties",
                "--spring.config.additional-location=",
                "--spring.datasource.url=jdbc:h2:file:./build/admin-operations-preview-db;MODE=PostgreSQL;DB_CLOSE_ON_EXIT=FALSE",
                "--spring.jpa.hibernate.ddl-auto=update", "--spring.flyway.enabled=false",
                "--server.address=127.0.0.1", "--server.port=8080", "--jwt.secret=" + secret,
                "--spring.servlet.multipart.max-file-size=10MB", "--spring.servlet.multipart.max-request-size=50MB",
                "--jwt.access-token-expiration=7200000", "--jwt.refresh-token-expiration=14400000",
                "--app.cors.allowed-origins=http://127.0.0.1:3001,http://localhost:3001,http://127.0.0.1:3000,http://localhost:3000",
                "--app.users.hidden-email-domains=coala.invalid,coala.local,example.invalid",
                // No Redis locally: chat fan-out and presence are stubbed below.
                "--app.chat.realtime.enabled=false", "--spring.main.allow-bean-definition-overriding=true",
                "--spring.main.banner-mode=off");
        var users = context.getBean(UserRepository.class);
        var catalog = context.getBean(EducationCatalogService.class);
        var passwords = context.getBean(PasswordEncoder.class);
        String email = "education-preview@example.invalid";
        User admin = users.findByEmail(email).orElseGet(() -> users.saveAndFlush(User.builder()
                .email(email).password(passwords.encode(UUID.randomUUID().toString())).name("Local preview")
                .nickname("교육 미리보기").githubId("coala-education-preview").studentId("education-preview")
                .department("Local").academicStatus(AcademicStatus.ENROLLED).role(UserRole.STAFF).verified(true).build()));
        if (!context.getBean(EducationSubjectRepository.class).existsById("hacking")) {
            catalog.saveSubject("hacking", new EducationDtos.SubjectInput("hacking", "해킹", "암호학 · 웹 보안 · 포렌식 · 리버싱 · 시스템 보안", 0, true, null), admin);
            catalog.saveSubject("algorithms", new EducationDtos.SubjectInput("algorithms", "알고리즘", "자료구조 · 알고리즘 · 문제 해결", 1, true, null), admin);
        }
        if (context.getBean(EmploymentOptionRepository.class).count() == 0) {
            var seed = new ResourceDatabasePopulator(new ClassPathResource("db/migration/V20261126_2101__seed_employment_options.sql"));
            seed.setSqlScriptEncoding("UTF-8");
            seed.execute(context.getBean(DataSource.class));
        }
        Path bundle = Path.of("build/latest.education-import.json");
        if (Files.isRegularFile(bundle)) catalog.importBundle(new ObjectMapper().readValue(bundle.toFile(), EducationDtos.ImportBundle.class), admin);
        var tokens = context.getBean(JwtTokenProvider.class).generateTokenInfo(admin.getId().toString(), Map.of("role", admin.getRole().authority()));
        context.getBean(RefreshTokenStore.class).save(admin.getId().toString(), tokens.refreshToken());
        new ObjectMapper().findAndRegisterModules().writeValue(Path.of("build/education-preview-session.json").toFile(), Map.of("accessToken", tokens.accessToken(), "refreshToken", tokens.refreshToken(), "user", UserResponse.from(admin)));
        System.out.println("LOCAL_PREVIEW_READY http://127.0.0.1:8080 (persistent local H2; runtime disabled)");
    }
    @TestConfiguration
    static class PreviewConfiguration {
        @Bean org.springframework.data.redis.listener.RedisMessageListenerContainer notificationRedisListener() {
            return org.mockito.Mockito.mock(org.springframework.data.redis.listener.RedisMessageListenerContainer.class);
        }
        @Bean @Primary com.example.coalawebbackend.api.chat.ChatEventBridge previewChatEvents() {
            return org.mockito.Mockito.mock(com.example.coalawebbackend.api.chat.ChatEventBridge.class);
        }
        @Bean @Primary com.example.coalawebbackend.api.chat.ChatPresence previewChatPresence() {
            var presence = org.mockito.Mockito.mock(com.example.coalawebbackend.api.chat.ChatPresence.class);
            org.mockito.Mockito.when(presence.status(org.mockito.ArgumentMatchers.any())).thenAnswer(call ->
                    new com.example.coalawebbackend.api.chat.ChatPresence.Status(call.getArgument(0), false));
            return presence;
        }
        @Bean @Primary LogoutTokenStore previewLogoutTokenStore() { return org.mockito.Mockito.mock(LogoutTokenStore.class); }
        @Bean @Primary RefreshTokenStore previewRefreshTokenStore() {
            var store = org.mockito.Mockito.mock(RefreshTokenStore.class);
            var tokens = new java.util.concurrent.ConcurrentHashMap<String, String>();
            org.mockito.Mockito.doAnswer(call -> { tokens.put(call.getArgument(0), call.getArgument(1)); return null; }).when(store).save(org.mockito.ArgumentMatchers.anyString(), org.mockito.ArgumentMatchers.anyString());
            org.mockito.Mockito.when(store.validate(org.mockito.ArgumentMatchers.anyString(), org.mockito.ArgumentMatchers.anyString())).thenAnswer(call -> java.util.Objects.equals(tokens.get(call.getArgument(0)), call.getArgument(1)));
            org.mockito.Mockito.doAnswer(call -> { tokens.remove(call.getArgument(0)); return null; }).when(store).delete(org.mockito.ArgumentMatchers.anyString());
            return store;
        }
    }
}
