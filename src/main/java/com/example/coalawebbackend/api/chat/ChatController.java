package com.example.coalawebbackend.api.chat;

import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/chat")
@RequiredArgsConstructor
@Tag(name = "Chat API", description = "개인·그룹 채팅 및 메시지 동기화")
public class ChatController {
    private final ChatService service;
    private final ChatPresence presence;

    @PostMapping("/rooms/direct")
    public ChatDtos.Room direct(@AuthenticationPrincipal String actor, @Valid @RequestBody ChatDtos.DirectRequest request) {
        return service.direct(Long.valueOf(actor), request.userId());
    }

    @PostMapping("/rooms/group")
    @ResponseStatus(HttpStatus.CREATED)
    public ChatDtos.Room group(@AuthenticationPrincipal String actor, @Valid @RequestBody ChatDtos.GroupRequest request) {
        return service.group(Long.valueOf(actor), request);
    }

    @GetMapping("/rooms")
    public ChatDtos.Rooms list(@AuthenticationPrincipal String actor,
                               @RequestParam(defaultValue = "0") int page, @RequestParam(defaultValue = "30") int size) {
        return service.list(Long.valueOf(actor), page, size);
    }

    @GetMapping("/rooms/{roomId}")
    public ChatDtos.Room get(@AuthenticationPrincipal String actor, @PathVariable String roomId) {
        return service.get(Long.valueOf(actor), roomId);
    }

    @PutMapping("/rooms/{roomId}/image")
    public ChatDtos.Room image(@AuthenticationPrincipal String actor, @PathVariable String roomId,
                              @Valid @RequestBody ChatDtos.RoomImageRequest request) {
        return service.changeImage(Long.valueOf(actor), roomId, request.imageAttachmentId());
    }

    @PostMapping("/rooms/{roomId}/members")
    public ChatDtos.Room invite(@AuthenticationPrincipal String actor, @PathVariable String roomId,
                                @Valid @RequestBody ChatDtos.InviteRequest request) {
        return service.invite(Long.valueOf(actor), roomId, request.userIds());
    }

    @DeleteMapping("/rooms/{roomId}/members/me")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void leave(@AuthenticationPrincipal String actor, @PathVariable String roomId) {
        service.leave(Long.valueOf(actor), roomId);
    }

    @GetMapping("/rooms/{roomId}/messages")
    public ChatDtos.Messages history(@AuthenticationPrincipal String actor, @PathVariable String roomId,
                                     @RequestParam(required = false) Long before,
                                     @RequestParam(required = false) Long after,
                                     @RequestParam(defaultValue = "50") int limit) {
        return service.history(Long.valueOf(actor), roomId, before, after, limit);
    }

    @PostMapping("/rooms/{roomId}/messages")
    public ChatDtos.Message send(@AuthenticationPrincipal String actor, @PathVariable String roomId,
                                 @Valid @RequestBody ChatDtos.SendRequest request) {
        return service.send(Long.valueOf(actor), roomId, request);
    }

    @PutMapping("/rooms/{roomId}/read")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void read(@AuthenticationPrincipal String actor, @PathVariable String roomId,
                     @Valid @RequestBody ChatDtos.ReadRequest request) {
        service.read(Long.valueOf(actor), roomId, request.sequence());
    }

    @GetMapping("/rooms/{roomId}/presence")
    public List<ChatPresence.Status> presence(@AuthenticationPrincipal String actor, @PathVariable String roomId) {
        return service.participants(Long.valueOf(actor), roomId).stream().map(presence::status).toList();
    }
}
