package com.example.coalawebbackend.domain.notification.repository;

import com.example.coalawebbackend.domain.notification.entity.InfoInterestPreference;
import java.util.List;
import org.springframework.data.jpa.repository.*;

public interface InfoInterestPreferenceRepository extends JpaRepository<InfoInterestPreference, Long> {
    @Query("select p.userId from InfoInterestPreference p where p.enabled = true order by p.userId")
    List<Long> enabledUsers();
}
