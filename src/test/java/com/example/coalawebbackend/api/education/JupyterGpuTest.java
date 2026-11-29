package com.example.coalawebbackend.api.education;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.util.zip.ZipInputStream;
import org.junit.jupiter.api.Test;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.ZSetOperations;
import org.springframework.http.HttpStatus;

class JupyterGpuTest {
    @Test
    void packagesOnlyThePythonCodeAsMainPy() throws Exception {
        String source = "print('안녕 GPU')";
        try (var zip = new ZipInputStream(new ByteArrayInputStream(JupyterGpuClient.archive(source)))) {
            assertThat(zip.getNextEntry().getName()).isEqualTo("main.py");
            assertThat(new String(zip.readAllBytes(), StandardCharsets.UTF_8)).isEqualTo(source);
            assertThat(zip.getNextEntry()).isNull();
        }
    }

    @Test
    @SuppressWarnings("unchecked")
    void cannotReadOrCancelAnotherMembersJobWithTheSharedKey() {
        var gpu = mock(JupyterGpuClient.class);
        var redis = mock(StringRedisTemplate.class);
        ZSetOperations<String, String> jobs = mock(ZSetOperations.class);
        when(redis.opsForZSet()).thenReturn(jobs);
        var users = mock(UserService.class);
        var member = mock(User.class);
        when(member.isVerified()).thenReturn(true);
        when(users.findById("42")).thenReturn(member);
        var controller = new JupyterGpuController(gpu, redis, users);
        UUID id = UUID.randomUUID();
        assertThatThrownBy(() -> controller.detail("42", id)).isInstanceOfSatisfying(
                JupyterGpuClient.GpuFailure.class, ex -> assertThat(ex.status).isEqualTo(HttpStatus.NOT_FOUND));
        assertThatThrownBy(() -> controller.cancel("42", id)).isInstanceOfSatisfying(
                JupyterGpuClient.GpuFailure.class, ex -> assertThat(ex.status).isEqualTo(HttpStatus.NOT_FOUND));
        verifyNoInteractions(gpu);
    }
}
