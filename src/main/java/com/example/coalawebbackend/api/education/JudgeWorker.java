package com.example.coalawebbackend.api.education;

import java.util.concurrent.*;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.SmartLifecycle;
import org.springframework.stereotype.Component;

@Component @RequiredArgsConstructor @Slf4j
@ConditionalOnProperty(name = "app.judge.worker.enabled", havingValue = "true", matchIfMissing = true)
public class JudgeWorker implements SmartLifecycle {
    private final JudgeService judge;
    private ScheduledExecutorService executor;
    public synchronized void start() {
        if (isRunning()) return;
        executor = Executors.newSingleThreadScheduledExecutor(r -> { var t = new Thread(r, "judge-worker"); t.setDaemon(true); return t; });
        executor.scheduleWithFixedDelay(() -> {
            try { judge.processNext(); }
            catch (RuntimeException error) { log.warn("Judge worker will retry queued work: {}", error.getClass().getSimpleName()); }
        }, 1, 1, TimeUnit.SECONDS);
    }
    public synchronized void stop() { if (executor != null) executor.shutdownNow(); }
    public synchronized boolean isRunning() { return executor != null && !executor.isShutdown(); }
}
