package com.example.coalawebbackend.domain.recruit.repository;

import com.example.coalawebbackend.domain.recruit.entity.RecruitComment;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface RecruitCommentRepository extends JpaRepository<RecruitComment, Long> {

    List<RecruitComment> findByRecruitPost_IdOrderByCreatedAtAsc(String recruitId);

    @org.springframework.data.jpa.repository.Query("""
            select c from RecruitComment c
            where c.recruitPost.id in :recruitIds
            order by c.createdAt asc, c.id asc""")
    List<RecruitComment> findForRecruits(@org.springframework.data.repository.query.Param("recruitIds") java.util.Collection<String> recruitIds);

    void deleteByRecruitPost_Id(String recruitId);
}
