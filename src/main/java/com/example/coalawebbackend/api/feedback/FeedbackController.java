package com.example.coalawebbackend.api.feedback;

import com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/feedback")
@RequiredArgsConstructor
public class FeedbackController {
    private final FeedbackService service;
    @ModelAttribute
    public void noCache(jakarta.servlet.http.HttpServletResponse response) {
        response.setHeader("Cache-Control", "private, no-store");
    }
    @GetMapping
    public FeedbackDtos.Page list(@AuthenticationPrincipal String userId,
            @RequestParam(defaultValue = "false") boolean manage,
            @RequestParam(required = false) SiteFeedback.Status status,
            @RequestParam(defaultValue = "0") int page) {
        return service.list(Long.valueOf(userId), manage, status, page);
    }
    @GetMapping("/{id}")
    public FeedbackDtos.Detail get(@AuthenticationPrincipal String userId, @PathVariable Long id) {
        return service.get(Long.valueOf(userId), id);
    }
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public FeedbackDtos.Detail create(@AuthenticationPrincipal String userId, @Valid @RequestBody FeedbackDtos.Create request) {
        return service.create(Long.valueOf(userId), request);
    }
    @PostMapping("/attachments")
    @ResponseStatus(HttpStatus.CREATED)
    public AttachmentUploadResponse upload(@AuthenticationPrincipal String userId, @RequestParam("file") MultipartFile file) {
        return service.upload(Long.valueOf(userId), file);
    }
    @PatchMapping("/{id}")
    public FeedbackDtos.Detail respond(@AuthenticationPrincipal String userId, @PathVariable Long id,
                                       @Valid @RequestBody FeedbackDtos.Update request) {
        return service.respond(Long.valueOf(userId), id, request);
    }
}
