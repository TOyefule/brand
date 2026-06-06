package com.opengram.dto.response;

public record UserProfileResponse(
    Long id,
    String username,
    String bio,
    String avatarUrl,
    String websiteUrl,
    long postCount,
    long followerCount,
    long followingCount,
    boolean isFollowing
) {}
