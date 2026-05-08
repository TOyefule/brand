package com.opengram.service;

import com.opengram.dto.request.UpdateProfileRequest;
import com.opengram.dto.response.UserProfileResponse;
import com.opengram.model.Follow;
import com.opengram.model.User;
import com.opengram.repository.FollowRepository;
import com.opengram.repository.PostRepository;
import com.opengram.repository.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@Service
@RequiredArgsConstructor
public class UserService {

    private final UserRepository userRepository;
    private final FollowRepository followRepository;
    private final PostRepository postRepository;
    private final StorageService storageService;

    public UserProfileResponse getProfile(String username, Long viewerId) {
        User user = findByUsername(username);
        boolean isFollowing = viewerId != null &&
            followRepository.existsByFollowerIdAndFollowingId(viewerId, user.getId());
        return toProfileResponse(user, viewerId, isFollowing);
    }

    @Transactional
    public void follow(Long followerId, Long targetId) {
        if (followerId.equals(targetId)) throw new IllegalArgumentException("Cannot follow yourself");
        if (followRepository.existsByFollowerIdAndFollowingId(followerId, targetId)) return;
        User follower = userRepository.getReferenceById(followerId);
        User target = userRepository.getReferenceById(targetId);
        followRepository.save(new Follow(follower, target));
    }

    @Transactional
    public void unfollow(Long followerId, Long targetId) {
        followRepository.deleteByFollowerIdAndFollowingId(followerId, targetId);
    }

    @Transactional
    public UserProfileResponse updateProfile(Long userId, UpdateProfileRequest req) {
        User user = userRepository.findById(userId).orElseThrow();
        if (req.bio() != null) user.setBio(req.bio());
        if (req.websiteUrl() != null) user.setWebsiteUrl(req.websiteUrl());
        userRepository.save(user);
        return toProfileResponse(user, userId, false);
    }

    @Transactional
    public String updateAvatar(Long userId, MultipartFile file) throws IOException {
        User user = userRepository.findById(userId).orElseThrow();
        if (user.getAvatarUrl() != null) {
            try { storageService.delete(user.getAvatarUrl()); } catch (Exception ignored) {}
        }
        String url = storageService.upload(file, "avatars");
        user.setAvatarUrl(url);
        userRepository.save(user);
        return url;
    }

    public User findByUsername(String username) {
        return userRepository.findByUsername(username)
            .orElseThrow(() -> new UsernameNotFoundException("User not found: " + username));
    }

    public User findById(Long id) {
        return userRepository.findById(id).orElseThrow();
    }

    private UserProfileResponse toProfileResponse(User user, Long viewerId, boolean isFollowing) {
        return new UserProfileResponse(
            user.getId(),
            user.getUsername(),
            user.getBio(),
            user.getAvatarUrl(),
            user.getWebsiteUrl(),
            postRepository.countByUserId(user.getId()),
            followRepository.countByFollowingId(user.getId()),
            followRepository.countByFollowerId(user.getId()),
            isFollowing
        );
    }
}
