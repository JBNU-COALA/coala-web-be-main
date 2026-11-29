package com.example.coalawebbackend.api.education;

import static com.example.coalawebbackend.api.education.JupyterGpuClient.GpuFailure;

import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.user.service.UserService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/education/jupyter/gpu")
class JupyterGpuController {
    private static final Duration RETENTION = Duration.ofDays(31);
    private static final Duration SUBMIT_LOCK = Duration.ofSeconds(90);
    private static final DefaultRedisScript<Long> UNLOCK = new DefaultRedisScript<>(
            "if redis.call('get',KEYS[1]) == ARGV[1] then return redis.call('del',KEYS[1]) else return 0 end",
            Long.class);
    private final JupyterGpuClient gpu;
    private final StringRedisTemplate redis;
    private final UserService users;
    private final boolean enabled;

    JupyterGpuController(JupyterGpuClient gpu, StringRedisTemplate redis, UserService users,
            @Value("${APP_JUPYTER_GPU_ENABLED:false}") boolean enabled) {
        this.gpu = gpu;
        this.redis = redis;
        this.users = users;
        this.enabled = enabled;
    }

    record Submission(@NotBlank @Size(max = 100) String name, @NotBlank @Size(max = 500) String description,
                      @NotBlank @Pattern(regexp = "[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}") String tier,
                      @Min(60) @Max(604800) int timeoutSeconds, @NotBlank @Size(max = 262144) String code) {}

    @GetMapping("/status")
    Map<String, Object> status(@AuthenticationPrincipal String userId) {
        member(userId);
        List<JupyterGpuClient.Tier> tiers = enabled ? gpu.tiers() : List.of();
        return Map.of("available", !tiers.isEmpty(), "tiers", tiers);
    }

    @GetMapping("/jobs")
    Set<String> list(@AuthenticationPrincipal String userId) {
        member(userId);
        requireEnabled();
        Set<String> ids = redis.opsForZSet().reverseRange(jobsKey(userId), 0, 19);
        return ids == null ? Set.of() : ids;
    }

    @PostMapping("/jobs")
    JupyterGpuClient.Job submit(@AuthenticationPrincipal String userId, @Valid @RequestBody Submission input) {
        member(userId);
        requireEnabled();
        String lockKey = "education:jupyter:gpu:submit:" + userId;
        String lock = UUID.randomUUID().toString();
        if (!Boolean.TRUE.equals(redis.opsForValue().setIfAbsent(lockKey, lock, SUBMIT_LOCK))) {
            throw new GpuFailure(HttpStatus.CONFLICT, "앞선 GPU 작업 제출을 확인 중입니다. 잠시 뒤 다시 시도해주세요.");
        }
        boolean release = false;
        try {
            if (gpu.tiers().stream().noneMatch(tier -> tier.id().equals(input.tier()))) {
                throw new GpuFailure(HttpStatus.BAD_REQUEST, "등록된 GPU 서버를 선택해주세요.");
            }
            var job = gpu.submit(input.name().strip(), input.description().strip(), input.tier(),
                    input.timeoutSeconds(), input.code());
            long now = System.currentTimeMillis();
            String key = jobsKey(userId);
            redis.opsForZSet().add(key, job.id().toString(), now);
            redis.expire(key, RETENTION);
            redis.opsForZSet().removeRangeByScore(key, 0, now - RETENTION.toMillis());
            release = true;
            return job;
        } catch (GpuFailure failure) {
            release = !failure.status.is5xxServerError();
            throw failure;
        } finally {
            if (release) {
                redis.execute(UNLOCK, List.of(lockKey), lock);
            }
        }
    }

    @GetMapping("/jobs/{id}")
    JupyterGpuClient.Job detail(@AuthenticationPrincipal String userId, @PathVariable UUID id) {
        owned(userId, id);
        return gpu.job(id);
    }

    @PostMapping("/jobs/{id}/cancel")
    JupyterGpuClient.Job cancel(@AuthenticationPrincipal String userId, @PathVariable UUID id) {
        owned(userId, id);
        JupyterGpuClient.Job job = gpu.job(id);
        if (!JupyterGpuClient.FINISHED.contains(job.state()) && !"CANCEL_REQUESTED".equals(job.state())) {
            gpu.cancel(id);
            return gpu.job(id);
        }
        return job;
    }

    @GetMapping("/jobs/{id}/log")
    List<String> log(@AuthenticationPrincipal String userId, @PathVariable UUID id, @RequestParam String stream) {
        owned(userId, id);
        if (!"stdout".equals(stream) && !"stderr".equals(stream)) {
            throw new GpuFailure(HttpStatus.BAD_REQUEST, "로그 종류가 올바르지 않습니다.");
        }
        return gpu.log(id, stream);
    }

    @GetMapping("/jobs/{id}/results")
    List<JupyterGpuClient.Output> results(@AuthenticationPrincipal String userId, @PathVariable UUID id) {
        owned(userId, id);
        return gpu.outputs(id);
    }

    @ExceptionHandler(GpuFailure.class)
    ResponseEntity<Map<String, String>> gpuError(GpuFailure failure) {
        return ResponseEntity.status(failure.status).body(Map.of("message", failure.getMessage()));
    }

    private void member(String userId) {
        if (userId == null || !userId.matches("[1-9][0-9]{0,18}")) {
            throw new GpuFailure(HttpStatus.UNAUTHORIZED, "COALA 로그인이 필요합니다.");
        }
        if (!users.findById(userId).isVerified()) {
            throw new CustomException(ErrorCode.EMAIL_NOT_VERIFIED);
        }
    }

    private void owned(String userId, UUID id) {
        member(userId);
        requireEnabled();
        Double submitted = redis.opsForZSet().score(jobsKey(userId), id.toString());
        if (submitted == null || submitted < System.currentTimeMillis() - RETENTION.toMillis()) {
            throw new GpuFailure(HttpStatus.NOT_FOUND, "내 GPU 작업을 찾을 수 없습니다.");
        }
    }

    private static String jobsKey(String userId) {
        return "education:jupyter:gpu:jobs:" + userId;
    }

    private void requireEnabled() {
        if (!enabled) {
            throw new GpuFailure(HttpStatus.SERVICE_UNAVAILABLE, "GPU 작업이 일시 중지되었습니다.");
        }
    }
}
