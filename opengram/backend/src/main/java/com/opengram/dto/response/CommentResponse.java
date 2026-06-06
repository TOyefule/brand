package com.opengram.dto.response;

import java.time.Instant;

public record CommentResponse(
    Long id,
    UserSummary user,
    String text,
    Instant createdAt
) {}
