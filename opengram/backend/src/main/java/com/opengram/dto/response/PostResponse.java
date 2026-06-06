package com.opengram.dto.response;

import java.time.Instant;

public record PostResponse(
    Long id,
    UserSummary user,
    String imageUrl,
    String caption,
    String aspectRatio,
    long likeCount,
    long commentCount,
    boolean likedByMe,
    boolean savedByMe,
    Instant createdAt
) {}
