package com.example.coalawebbackend.education;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.example.coalawebbackend.api.education.*;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.education.*;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import java.util.Base64;
import org.junit.jupiter.api.Test;

class EducationSeedKeyTest {
    @Test void missingOrIncorrectKeysNeverWriteCatalogOrAssetData() {
        var catalog = mock(EducationCatalogService.class);
        var challenges = mock(EducationChallengeRepository.class);
        var courses = mock(EducationCourseRepository.class);
        var subjects = mock(EducationSubjectRepository.class);
        var assets = mock(EducationAssetRepository.class);
        var permissions = mock(PermissionService.class);
        var actor = User.builder().verified(true).build();
        for (String key : new String[]{"", Base64.getEncoder().encodeToString(new byte[32])}) {
            var service = new EducationSeedService(key, catalog, challenges, courses, subjects, assets, permissions);
            assertThat(service.status(actor).get("available")).isEqualTo(false);
            assertThatThrownBy(() -> service.install(actor)).isInstanceOf(CustomException.class);
        }
        verifyNoInteractions(catalog, challenges, courses, assets);
    }
}
