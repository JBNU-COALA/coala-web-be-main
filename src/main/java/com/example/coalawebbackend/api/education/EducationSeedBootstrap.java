package com.example.coalawebbackend.api.education;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

/** Trusted encrypted release data only; never accepts client-provided imports. */
@Component @RequiredArgsConstructor @Slf4j
@ConditionalOnProperty(name = "app.education.install-on-startup", havingValue = "true")
public class EducationSeedBootstrap implements ApplicationRunner {
    private final EducationSeedService seed;
    @Override public void run(ApplicationArguments args) {
        var result = seed.installTrustedPack();
        log.info("Education release initialized: problems={}, courses={}, assets={}", result.get("challengesCreated"), result.get("coursesCreated"), result.get("assetsCreated"));
    }
}
