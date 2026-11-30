package com.example.coalawebbackend.api.services.service;

import com.example.coalawebbackend.api.services.dto.ServiceInquiryRequest;
import com.example.coalawebbackend.api.services.dto.ServiceInquiryResponse;
import com.example.coalawebbackend.api.services.dto.ServiceInquiryUpdateRequest;
import com.example.coalawebbackend.common.enums.ErrorCode;
import com.example.coalawebbackend.common.exception.CustomException;
import com.example.coalawebbackend.domain.instance.entity.ServiceInquiry;
import com.example.coalawebbackend.domain.instance.repository.ServiceInquiryRepository;
import com.example.coalawebbackend.domain.moderation.service.PermissionService;
import com.example.coalawebbackend.domain.user.entity.User;
import java.time.LocalDate;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class ServiceInquiryManagementService {
    private final ServiceInquiryRepository inquiries;
    private final PermissionService permissions;

    @Transactional(readOnly = true)
    public List<ServiceInquiryResponse> list(User actor, String prefix) {
        var rows = permissions.canModerate(actor)
                ? inquiries.findByIdStartingWithOrderByCreatedDateDesc(prefix)
                : inquiries.findByUser_IdAndIdStartingWithOrderByCreatedDateDesc(actor.getId(), prefix);
        return rows.stream().map(ServiceInquiryResponse::from).toList();
    }

    @Transactional
    public ServiceInquiryResponse create(User actor, String prefix, ServiceInquiryRequest request) {
        String content = request.content().trim();
        var inquiry = ServiceInquiry.builder()
                .id(prefix + UUID.randomUUID().toString().substring(0, 8))
                .title(request.title().trim()).summary(content.length() > 100 ? content.substring(0, 100) : content)
                .content(content).author(actor.getName()).user(actor).createdDate(LocalDate.now())
                .status("검토 중").statusClass("status--pending").build();
        return ServiceInquiryResponse.from(inquiries.save(inquiry));
    }

    @Transactional
    public ServiceInquiryResponse update(User actor, String id, String prefix, ServiceInquiryUpdateRequest request) {
        permissions.assertModerator(actor);
        var inquiry = inquiries.findById(id).filter(row -> row.getId().startsWith(prefix))
                .orElseThrow(() -> new CustomException(ErrorCode.RESOURCE_NOT_FOUND));
        inquiry.respond(request.status(), request.reply());
        return ServiceInquiryResponse.from(inquiry);
    }
}
