package com.opengram.controller;

import com.opengram.dto.request.UpdateProfileRequest;
import com.opengram.dto.response.UserProfileResponse;
import com.opengram.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@RestController
@RequestMapping("/api/users")
@RequiredArgsConstructor
public class UserController {

    private final UserService userService;

    @GetMapping("/{username}")
    public ResponseEntity<UserProfileResponse> getProfile(
        @PathVariable String username,
        @AuthenticationPrincipal UserDetails principal
    ) {
        Long viewerId = resolveId(principal);
        return ResponseEntity.ok(userService.getProfile(username, viewerId));
    }

    @PatchMapping("/me")
    public ResponseEntity<UserProfileResponse> updateProfile(
        @AuthenticationPrincipal UserDetails principal,
        @Valid @RequestBody UpdateProfileRequest req
    ) {
        Long userId = resolveId(principal);
        return ResponseEntity.ok(userService.updateProfile(userId, req));
    }

    @PostMapping("/me/avatar")
    public ResponseEntity<String> updateAvatar(
        @AuthenticationPrincipal UserDetails principal,
        @RequestParam("file") MultipartFile file
    ) throws IOException {
        Long userId = resolveId(principal);
        return ResponseEntity.ok(userService.updateAvatar(userId, file));
    }

    @PostMapping("/{id}/follow")
    public ResponseEntity<Void> follow(
        @AuthenticationPrincipal UserDetails principal,
        @PathVariable Long id
    ) {
        userService.follow(resolveId(principal), id);
        return ResponseEntity.ok().build();
    }

    @DeleteMapping("/{id}/follow")
    public ResponseEntity<Void> unfollow(
        @AuthenticationPrincipal UserDetails principal,
        @PathVariable Long id
    ) {
        userService.unfollow(resolveId(principal), id);
        return ResponseEntity.noContent().build();
    }

    private Long resolveId(UserDetails principal) {
        if (principal == null) return null;
        return userService.findByUsername(principal.getUsername()).getId();
    }
}
