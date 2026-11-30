package com.example.coalawebbackend.api.feedback;

import com.example.coalawebbackend.api.attachment.dto.AttachmentUploadResponse;
import jakarta.validation.constraints.*;
import java.time.Instant;
import java.util.List;

public final class FeedbackDtos {
    private FeedbackDtos() {}
    public record Create(@NotNull SiteFeedback.Category category, @NotBlank @Size(max = 100) String title,
                         @NotBlank @Size(max = 10000) String content,
                         @Size(max = 5) List<@NotNull @Positive Long> attachmentIds) {}
    public record Update(@NotNull SiteFeedback.Status status, @Size(max = 10000) String reply,
                         @NotNull @PositiveOrZero Long version) {}
    public record Summary(Long id, Long authorId, String authorName, SiteFeedback.Category category, String title,
                          SiteFeedback.Status status, Instant createdAt, Instant updatedAt) {}
    public record Detail(Summary feedback, String content, String reply, Long respondedBy, Instant respondedAt,
                         long version, List<AttachmentUploadResponse> attachments) {}
    public record Page(List<Summary> items, boolean hasNext) {}
}
