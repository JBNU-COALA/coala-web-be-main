package com.example.coalawebbackend.domain.site.repository;

import com.example.coalawebbackend.domain.site.entity.SiteBanner;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface SiteBannerRepository extends JpaRepository<SiteBanner, Long> {
    List<SiteBanner> findAllByOrderBySortOrderAscIdAsc();
    List<SiteBanner> findByEnabledTrueOrderBySortOrderAscIdAsc();
    @Query("select (count(b) > 0) from SiteBanner b where b.imageUrl like concat('%', :reference, '%')")
    boolean existsByImageReference(@Param("reference") String reference);
}
