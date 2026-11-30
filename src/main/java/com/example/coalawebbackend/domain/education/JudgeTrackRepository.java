package com.example.coalawebbackend.domain.education;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface JudgeTrackRepository extends JpaRepository<JudgeTrack, String> {
    List<JudgeTrack> findAllByOrderBySortOrderAscIdAsc();
}
