package com.opengram.controller;

import com.opengram.dto.request.CommentRequest;
import com.opengram.dto.response.*;
import com.opengram.service.EngagementService;
import com.opengram.service.PostService;
import com.opengram.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.time.Instant;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/posts")
@RequiredArgsConstructor
public class PostController {

    private final PostService postService;
    private final EngagementService engagementService;
    private final UserService userService;

    @PostMapping(consumes = "multipart/form-data")
    public ResponseEntity<PostResponse> createPost(
        @AuthenticationPrincipal UserDetails principal,
        @RequestParam("image") MultipartFile image,
        @RequestParam(required = false) String caption,
        @RequestParam(required = false, defaultValue = "SQUARE") String aspectRatio
    ) throws IOException {
        Long userId = id(principal);
        return ResponseEntity.status(HttpStatus.CREATED)
            .body(postService.createPost(userId, image, caption, aspectRatio));
    }

    @GetMapping("/feed")
    public ResponseEntity<FeedPage> getFeed(
        @AuthenticationPrincipal UserDetails principal,
        @RequestParam(required = false) String cursor,
        @RequestParam(defaultValue = "12") int size
    ) {
        Long userId = id(principal);
        Instant cursorInstant = cursor != null ? Instant.parse(cursor) : null;
        return ResponseEntity.ok(postService.getFeed(userId, cursorInstant, Math.min(size, 30)));
    }

    @GetMapping("/{id}")
    public ResponseEntity<PostResponse> getPost(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal
    ) {
        return ResponseEntity.ok(postService.getPost(id, idOrNull(principal)));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deletePost(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal
    ) {
        postService.deletePost(id, id(principal));
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/{id}/like")
    public ResponseEntity<Map<String, Boolean>> toggleLike(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal
    ) {
        boolean liked = engagementService.toggleLike(id(principal), id);
        return ResponseEntity.ok(Map.of("liked", liked));
    }

    @PostMapping("/{id}/save")
    public ResponseEntity<Map<String, Boolean>> toggleSave(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal
    ) {
        boolean saved = engagementService.toggleSave(id(principal), id);
        return ResponseEntity.ok(Map.of("saved", saved));
    }

    @GetMapping("/{id}/comments")
    public ResponseEntity<List<CommentResponse>> getComments(@PathVariable Long id) {
        return ResponseEntity.ok(engagementService.getComments(id));
    }

    @PostMapping("/{id}/comment")
    public ResponseEntity<CommentResponse> addComment(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal,
        @Valid @RequestBody CommentRequest req
    ) {
        return ResponseEntity.status(HttpStatus.CREATED)
            .body(engagementService.addComment(id(principal), id, req));
    }

    private Long id(UserDetails principal) {
        return userService.findByUsername(principal.getUsername()).getId();
    }

    private Long idOrNull(UserDetails principal) {
        return principal != null ? userService.findByUsername(principal.getUsername()).getId() : null;
    }
}
