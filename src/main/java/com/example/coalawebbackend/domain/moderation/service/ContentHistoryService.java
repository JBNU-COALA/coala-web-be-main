package com.example.coalawebbackend.domain.moderation.service;

import com.example.coalawebbackend.domain.comment.entity.Comment;
import com.example.coalawebbackend.domain.moderation.entity.*;
import com.example.coalawebbackend.domain.moderation.repository.*;
import com.example.coalawebbackend.domain.post.entity.Post;
import com.example.coalawebbackend.domain.user.entity.User;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service @RequiredArgsConstructor @Transactional
public class ContentHistoryService {
    private final PostHistoryRepository postHistoryRepository;
    private final CommentHistoryRepository commentHistoryRepository;

    public void record(Post post, User actor, ContentHistoryAction action, String reason) {
        postHistoryRepository.save(PostHistory.builder()
                .post(post)
                .actor(actor)
                .action(action)
                .title(post.getTitle())
                .content(post.getContent())
                .status(post.getStatus())
                .reason(reason)
                .build());
    }

    public void record(Comment comment, User actor, ContentHistoryAction action, String reason) {
        commentHistoryRepository.save(CommentHistory.builder()
                .comment(comment)
                .actor(actor)
                .action(action)
                .content(comment.getContent())
                .status(comment.getStatus())
                .reason(reason)
                .build());
    }
}
