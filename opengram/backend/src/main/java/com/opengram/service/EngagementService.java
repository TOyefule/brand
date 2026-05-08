package com.opengram.service;

import com.opengram.dto.request.CommentRequest;
import com.opengram.dto.response.CommentResponse;
import com.opengram.dto.response.UserSummary;
import com.opengram.model.Comment;
import com.opengram.model.Like;
import com.opengram.model.Post;
import com.opengram.model.SavedPost;
import com.opengram.model.User;
import com.opengram.repository.*;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class EngagementService {

    private final LikeRepository likeRepository;
    private final CommentRepository commentRepository;
    private final SavedPostRepository savedPostRepository;
    private final PostRepository postRepository;
    private final UserService userService;

    @Transactional
    public boolean toggleLike(Long userId, Long postId) {
        if (likeRepository.existsByUserIdAndPostId(userId, postId)) {
            likeRepository.deleteByUserIdAndPostId(userId, postId);
            return false;
        }
        User user = userService.findById(userId);
        Post post = postRepository.getReferenceById(postId);
        likeRepository.save(new Like(user, post));
        return true;
    }

    @Transactional
    public CommentResponse addComment(Long userId, Long postId, CommentRequest req) {
        User user = userService.findById(userId);
        Post post = postRepository.findById(postId).orElseThrow();
        Comment comment = new Comment();
        comment.setUser(user);
        comment.setPost(post);
        comment.setText(req.text());
        commentRepository.save(comment);
        return toCommentResponse(comment);
    }

    public List<CommentResponse> getComments(Long postId) {
        return commentRepository.findByPostIdOrderByCreatedAtAsc(postId).stream()
            .map(this::toCommentResponse)
            .toList();
    }

    @Transactional
    public boolean toggleSave(Long userId, Long postId) {
        if (savedPostRepository.existsByUserIdAndPostId(userId, postId)) {
            savedPostRepository.deleteByUserIdAndPostId(userId, postId);
            return false;
        }
        User user = userService.findById(userId);
        Post post = postRepository.getReferenceById(postId);
        savedPostRepository.save(new SavedPost(user, post));
        return true;
    }

    private CommentResponse toCommentResponse(Comment c) {
        User u = c.getUser();
        return new CommentResponse(
            c.getId(),
            new UserSummary(u.getId(), u.getUsername(), u.getAvatarUrl()),
            c.getText(),
            c.getCreatedAt()
        );
    }
}
