package com.example.coalawebbackend.domain.education;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.NoArgsConstructor;

/** Singleton row: serializes claims across Pods for the single-capacity judge runtime. */
@Entity @Table(name = "judge_queue_gate") @NoArgsConstructor
public class JudgeQueueGate {
    @Id private Long id = 1L;
}
