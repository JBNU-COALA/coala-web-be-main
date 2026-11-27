package com.example.coalawebbackend.domain.moderation.service;

import com.example.coalawebbackend.domain.moderation.entity.AdminActionLog;
import com.example.coalawebbackend.domain.moderation.entity.AdminActionType;
import com.example.coalawebbackend.domain.moderation.entity.AdminAuditTargetType;
import com.example.coalawebbackend.domain.moderation.entity.ModerationTargetType;
import com.example.coalawebbackend.domain.moderation.repository.AdminActionLogRepository;
import com.example.coalawebbackend.domain.user.entity.User;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class AdminAuditService {

    private final AdminActionLogRepository adminActionLogRepository;

    public void log(
            User admin,
            ModerationTargetType targetType,
            Long targetId,
            AdminActionType action,
            String reason,
            HttpServletRequest request
    ) {
        adminActionLogRepository.save(AdminActionLog.builder()
                .admin(admin)
                .targetType(AdminAuditTargetType.valueOf(targetType.name()))
                .targetId(targetId)
                .action(action)
                .reason(reason == null || reason.isBlank() ? "사유 미입력" : reason.trim())
                .ipAddress(request == null ? null : request.getRemoteAddr())
                .userAgent(request == null ? null : request.getHeader("User-Agent"))
                .build());
    }
    public void operation(User admin, AdminAuditTargetType type, AdminActionType action, String reference) {
        adminActionLogRepository.save(AdminActionLog.builder().admin(admin).targetType(type).targetId(0L)
                .action(action).reason(reference == null ? "" : reference.substring(0, Math.min(reference.length(), 500))).build());
    }
}
