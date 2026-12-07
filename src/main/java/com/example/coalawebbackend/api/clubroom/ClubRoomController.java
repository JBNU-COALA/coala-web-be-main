package com.example.coalawebbackend.api.clubroom;

import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import java.time.LocalDate;
import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/club-rooms")
@RequiredArgsConstructor
public class ClubRoomController {
    private final ClubRoomService service;

    @ModelAttribute
    public void noCache(HttpServletResponse response) {
        response.setHeader("Cache-Control", "private, no-store");
    }

    @GetMapping
    public List<ClubRoomDtos.Room> rooms(@AuthenticationPrincipal String userId) {
        return service.listRooms(Long.valueOf(userId));
    }

    @GetMapping("/{roomId}")
    public ClubRoomDtos.Room room(@AuthenticationPrincipal String userId, @PathVariable Long roomId) {
        return service.getRoom(Long.valueOf(userId), roomId);
    }

    @PutMapping("/{roomId}")
    public ClubRoomDtos.Room updateRoom(@AuthenticationPrincipal String userId, @PathVariable Long roomId,
                                        @Valid @RequestBody ClubRoomDtos.UpdateRoom request) {
        return service.updateRoom(Long.valueOf(userId), roomId, request);
    }

    @GetMapping("/{roomId}/schedule")
    public ClubRoomDtos.Schedule schedule(@AuthenticationPrincipal String userId, @PathVariable Long roomId,
                                          @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate from,
                                          @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate to) {
        return service.schedule(Long.valueOf(userId), roomId, from, to);
    }

    @PostMapping("/{roomId}/reservations")
    @ResponseStatus(HttpStatus.CREATED)
    public ClubRoomDtos.Reservation reserve(@AuthenticationPrincipal String userId, @PathVariable Long roomId,
                                            @Valid @RequestBody ClubRoomDtos.CreateReservation request) {
        return service.reserve(Long.valueOf(userId), roomId, request);
    }

    @GetMapping("/reservations/me")
    public ClubRoomDtos.ReservationPage mine(@AuthenticationPrincipal String userId,
                                             @RequestParam(defaultValue = "UPCOMING") ClubRoomDtos.Scope scope,
                                             @RequestParam(defaultValue = "0") int page) {
        return service.mine(Long.valueOf(userId), scope, page);
    }

    @PostMapping("/reservations/{reservationId}/cancel")
    public ClubRoomDtos.Reservation cancel(@AuthenticationPrincipal String userId, @PathVariable Long reservationId,
                                           @Valid @RequestBody(required = false) ClubRoomDtos.Cancel request) {
        return service.cancel(Long.valueOf(userId), reservationId, request == null ? null : request.reason());
    }

    @PostMapping("/{roomId}/blocks")
    @ResponseStatus(HttpStatus.CREATED)
    public ClubRoomDtos.BlockCreated block(@AuthenticationPrincipal String userId, @PathVariable Long roomId,
                                           @Valid @RequestBody ClubRoomDtos.CreateBlock request) {
        return service.block(Long.valueOf(userId), roomId, request);
    }

    @DeleteMapping("/blocks/{blockId}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void unblock(@AuthenticationPrincipal String userId, @PathVariable Long blockId) {
        service.unblock(Long.valueOf(userId), blockId);
    }
}
