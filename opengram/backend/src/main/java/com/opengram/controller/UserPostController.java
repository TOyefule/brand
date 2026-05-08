package com.opengram.controller;

import com.opengram.dto.response.PostResponse;
import com.opengram.service.PostService;
import com.opengram.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/users")
@RequiredArgsConstructor
public class UserPostController {

    private final PostService postService;
    private final UserService userService;

    @GetMapping("/{username}/posts")
    public ResponseEntity<List<PostResponse>> getUserPosts(
        @PathVariable String username,
        @AuthenticationPrincipal UserDetails principal
    ) {
        Long viewerId = principal != null ? userService.findByUsername(principal.getUsername()).getId() : null;
        Long profileUserId = userService.findByUsername(username).getId();
        return ResponseEntity.ok(postService.getUserPosts(profileUserId, viewerId));
    }
}
