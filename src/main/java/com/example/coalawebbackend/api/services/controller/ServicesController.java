package com.example.coalawebbackend.api.services.controller;

import com.example.coalawebbackend.api.services.dto.DomainApplicationRequest;
import com.example.coalawebbackend.api.services.dto.DomainApplicationResponse;
import com.example.coalawebbackend.api.services.dto.DomainApplicationUpdateRequest;
import com.example.coalawebbackend.api.services.dto.InstanceApplicationRequest;
import com.example.coalawebbackend.api.services.dto.InstanceApplicationResponse;
import com.example.coalawebbackend.api.services.dto.InstanceApplicationUpdateRequest;
import com.example.coalawebbackend.api.services.dto.MemberServiceRequest;
import com.example.coalawebbackend.api.services.dto.MemberServiceResponse;
import com.example.coalawebbackend.api.services.dto.ServiceInquiryRequest;
import com.example.coalawebbackend.api.services.dto.ServiceInquiryResponse;
import com.example.coalawebbackend.api.services.dto.ServiceInquiryUpdateRequest;
import com.example.coalawebbackend.api.services.service.DomainApplicationService;
import com.example.coalawebbackend.api.services.service.InstanceApplicationService;
import com.example.coalawebbackend.api.services.service.MemberServiceCatalogService;
import com.example.coalawebbackend.api.services.service.ServiceInquiryManagementService;
import com.example.coalawebbackend.domain.user.entity.User;
import com.example.coalawebbackend.domain.user.service.UserService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/services")
@Tag(name = "Services API", description = "유저 서비스, 인스턴스 신청, 문의사항 API")
public class ServicesController {

    private final MemberServiceCatalogService memberServiceCatalogService;
    private final InstanceApplicationService instanceApplicationService;
    private final DomainApplicationService domainApplicationService;
    private final UserService userService;
    private final ServiceInquiryManagementService inquiryManagement;

    @GetMapping
    @Operation(summary = "유저 서비스 목록 조회", description = "유저 서비스 카탈로그를 조회합니다.")
    public ResponseEntity<List<MemberServiceResponse>> getServices(
            @AuthenticationPrincipal String userId
    ) {
        return ResponseEntity.ok(memberServiceCatalogService.getServices(findActorOrNull(userId)));
    }

    @GetMapping("/{serviceId}")
    @Operation(summary = "유저 서비스 상세 조회", description = "서비스 ID로 서비스 상세 정보를 조회합니다.")
    public ResponseEntity<MemberServiceResponse> getService(
            @AuthenticationPrincipal String userId,
            @PathVariable String serviceId
    ) {
        return ResponseEntity.ok(memberServiceCatalogService.getService(serviceId, findActorOrNull(userId)));
    }

    @PostMapping
    @Operation(summary = "유저 서비스 등록", description = "유저 서비스를 등록합니다.")
    public ResponseEntity<MemberServiceResponse> createService(
            @AuthenticationPrincipal String userId,
            @Valid @RequestBody MemberServiceRequest request
    ) {
        User actor = userService.findById(userId);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(memberServiceCatalogService.createService(actor, request));
    }

    @PatchMapping("/{serviceId}")
    @Operation(summary = "유저 서비스 수정", description = "관리자가 유저 서비스 카탈로그 정보를 수정합니다.")
    public ResponseEntity<MemberServiceResponse> updateService(
            @AuthenticationPrincipal String userId,
            @PathVariable String serviceId,
            @Valid @RequestBody MemberServiceRequest request
    ) {
        User actor = userService.findById(userId);
        return ResponseEntity.ok(memberServiceCatalogService.updateService(actor, serviceId, request));
    }

    @DeleteMapping("/{serviceId}")
    @Operation(summary = "유저 서비스 삭제", description = "등록자 또는 관리자가 유저 서비스를 삭제합니다. 되돌릴 수 없습니다.")
    public ResponseEntity<Void> deleteService(
            @AuthenticationPrincipal String userId,
            @PathVariable String serviceId
    ) {
        memberServiceCatalogService.deleteService(userService.findById(userId), serviceId);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/instances/applications")
    @Operation(summary = "인스턴스 신청 목록 조회", description = "인스턴스 신청 내역을 조회합니다.")
    public ResponseEntity<List<InstanceApplicationResponse>> getInstanceApplications(
            @AuthenticationPrincipal String userId
    ) {
        return ResponseEntity.ok(instanceApplicationService.getApplications(userService.findById(userId)));
    }

    @GetMapping("/instances/applications/{applicationId}")
    @Operation(summary = "인스턴스 신청 상세 조회", description = "인스턴스 신청 ID로 상세 내역을 조회합니다.")
    public ResponseEntity<InstanceApplicationResponse> getInstanceApplication(
            @AuthenticationPrincipal String userId,
            @PathVariable String applicationId
    ) {
        return ResponseEntity.ok(instanceApplicationService.getApplication(userService.findById(userId), applicationId));
    }

    @PostMapping("/instances/applications")
    @Operation(summary = "인스턴스 신청 생성", description = "인스턴스 대여 신청을 생성합니다.")
    public ResponseEntity<InstanceApplicationResponse> createInstanceApplication(
            @AuthenticationPrincipal String userId,
            @Valid @RequestBody InstanceApplicationRequest request
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(instanceApplicationService.createApplication(userService.findById(userId), request));
    }

    @PatchMapping("/instances/applications/{applicationId}")
    @Operation(summary = "인스턴스 신청 수정/처리", description = "신청 내용 또는 승인/반려 상태를 변경합니다.")
    public ResponseEntity<InstanceApplicationResponse> updateInstanceApplication(
            @AuthenticationPrincipal String userId,
            @PathVariable String applicationId,
            @Valid @RequestBody InstanceApplicationUpdateRequest request
    ) {
        return ResponseEntity.ok(instanceApplicationService.updateApplication(userService.findById(userId), applicationId, request));
    }

    @GetMapping("/domains/applications")
    @Operation(summary = "도메인 신청 목록 조회", description = "도메인 신청 내역을 조회합니다. 관리자는 전체, 일반 사용자는 본인 신청만 조회합니다.")
    public ResponseEntity<List<DomainApplicationResponse>> getDomainApplications(
            @AuthenticationPrincipal String userId
    ) {
        return ResponseEntity.ok(domainApplicationService.getApplications(userService.findById(userId)));
    }

    @PostMapping("/domains/applications")
    @Operation(summary = "도메인 신청 생성", description = "서비스 도메인 신청을 생성합니다.")
    public ResponseEntity<DomainApplicationResponse> createDomainApplication(
            @AuthenticationPrincipal String userId,
            @Valid @RequestBody DomainApplicationRequest request
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(domainApplicationService.createApplication(userService.findById(userId), request));
    }

    @PatchMapping("/domains/applications/{applicationId}")
    @Operation(summary = "도메인 신청 처리", description = "도메인 신청 승인/반려 상태를 변경합니다.")
    public ResponseEntity<DomainApplicationResponse> updateDomainApplication(
            @AuthenticationPrincipal String userId,
            @PathVariable String applicationId,
            @Valid @RequestBody DomainApplicationUpdateRequest request
    ) {
        return ResponseEntity.ok(domainApplicationService.updateApplication(userService.findById(userId), applicationId, request));
    }

    @GetMapping("/domains/inquiries")
    @Operation(summary = "도메인 문의 목록 조회", description = "도메인 신청 관련 문의사항을 조회합니다.")
    public ResponseEntity<List<ServiceInquiryResponse>> getDomainInquiries(
            @AuthenticationPrincipal String userId
    ) {
        return ResponseEntity.ok(domainApplicationService.getInquiries(userService.findById(userId)));
    }

    @PostMapping("/domains/inquiries")
    @Operation(summary = "도메인 문의 등록", description = "도메인 신청 관련 문의사항을 등록합니다.")
    public ResponseEntity<ServiceInquiryResponse> createDomainInquiry(
            @AuthenticationPrincipal String userId,
            @Valid @RequestBody ServiceInquiryRequest request
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(domainApplicationService.createInquiry(userService.findById(userId), request));
    }

    @GetMapping("/instances/inquiries")
    @Operation(summary = "인스턴스 문의 목록 조회", description = "인스턴스 관련 문의사항을 조회합니다.")
    public ResponseEntity<List<ServiceInquiryResponse>> getInstanceInquiries(
            @AuthenticationPrincipal String userId
    ) {
        return ResponseEntity.ok(instanceApplicationService.getInquiries(userService.findById(userId)));
    }

    @PostMapping("/instances/inquiries")
    @Operation(summary = "인스턴스 문의 등록", description = "인스턴스 관련 문의사항을 등록합니다.")
    public ResponseEntity<ServiceInquiryResponse> createInstanceInquiry(
            @AuthenticationPrincipal String userId,
            @Valid @RequestBody ServiceInquiryRequest request
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(instanceApplicationService.createInquiry(userService.findById(userId), request));
    }

    @PatchMapping("/instances/inquiries/{id}")
    public ResponseEntity<ServiceInquiryResponse> updateInstanceInquiry(@PathVariable String id,
            @AuthenticationPrincipal String userId, @Valid @RequestBody ServiceInquiryUpdateRequest request) {
        return ResponseEntity.ok(inquiryManagement.update(userService.findById(userId), id, "inq-", request));
    }

    @PatchMapping("/domains/inquiries/{id}")
    public ResponseEntity<ServiceInquiryResponse> updateDomainInquiry(@PathVariable String id,
            @AuthenticationPrincipal String userId, @Valid @RequestBody ServiceInquiryUpdateRequest request) {
        return ResponseEntity.ok(inquiryManagement.update(userService.findById(userId), id, "dom-inq-", request));
    }

    private User findActorOrNull(String userId) {
        if (userId == null || userId.isBlank()) {
            return null;
        }
        try {
            Long.parseLong(userId);
        } catch (NumberFormatException e) {
            return null;
        }
        return userService.findById(userId);
    }
}
