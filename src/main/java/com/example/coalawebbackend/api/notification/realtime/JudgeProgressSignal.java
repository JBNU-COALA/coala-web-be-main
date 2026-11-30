package com.example.coalawebbackend.api.notification.realtime;
/** An authenticated client retrieves the current snapshots; no source or private cases go on the wire. */
public record JudgeProgressSignal(Long userId) {}
