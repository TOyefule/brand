package com.opengram.service;

import com.opengram.dto.response.FeedPage;
import com.opengram.dto.response.PostResponse;
import com.opengram.dto.response.UserSummary;
import com.opengram.model.Post;
import com.opengram.model.User;
import com.opengram.repository.*;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class PostService {

    private final PostRepository postRepository;
    private final LikeRepository likeRepository;
    private final SavedPostRepository savedPostRepository;
    private final CommentRepository commentRepository;
    private final StorageService storageService;
    private final UserService userService;

    @Transactional
    public PostResponse createPost(Long userId, MultipartFile image, String caption, String aspectRatio)
        throws IOException {
        User user = userService.findById(userId);
        String imageUrl = storageService.upload(image, "posts");
        Post post = new Post();
        post.setUser(user);
        post.setImageUrl(imageUrl);
        post.setCaption(caption);
        post.setAspectRatio(aspectRatio != null ? aspectRatio : "SQUARE");
        postRepository.save(post);
        return toResponse(post, userId);
    }

    public PostResponse getPost(Long postId, Long viewerId) {
        Post post = postRepository.findById(postId).orElseThrow();
        return toResponse(post, viewerId);
    }

    public FeedPage getFeed(Long userId, Instant cursor, int size) {
        Slice<Post> slice = postRepository.findFeedForUser(
            userId, cursor, PageRequest.of(0, size)
        );
        List<PostResponse> posts = slice.getContent().stream()
            .map(p -> toResponse(p, userId))
            .toList();
        Instant nextCursor = posts.isEmpty() ? null :
            slice.getContent().get(slice.getContent().size() - 1).getCreatedAt();
        return new FeedPage(posts, nextCursor, slice.hasNext());
    }

    public List<PostResponse> getUserPosts(Long profileUserId, Long viewerId) {
        return postRepository.findByUserIdOrderByCreatedAtDesc(profileUserId).stream()
            .map(p -> toResponse(p, viewerId))
            .toList();
    }

    @Transactional
    public void deletePost(Long postId, Long userId) {
        Post post = postRepository.findById(postId).orElseThrow();
        if (!post.getUser().getId().equals(userId)) {
            throw new SecurityException("Not authorized");
        }
        try { storageService.delete(post.getImageUrl()); } catch (Exception ignored) {}
        postRepository.delete(post);
    }

    private PostResponse toResponse(Post post, Long viewerId) {
        long likes = likeRepository.countByPostId(post.getId());
        long comments = commentRepository.countByPostId(post.getId());
        boolean liked = viewerId != null && likeRepository.existsByUserIdAndPostId(viewerId, post.getId());
        boolean saved = viewerId != null && savedPostRepository.existsByUserIdAndPostId(viewerId, post.getId());
        User u = post.getUser();
        return new PostResponse(
            post.getId(),
            new UserSummary(u.getId(), u.getUsername(), u.getAvatarUrl()),
            post.getImageUrl(),
            post.getCaption(),
            post.getAspectRatio(),
            likes, comments, liked, saved,
            post.getCreatedAt()
        );
    }
}
