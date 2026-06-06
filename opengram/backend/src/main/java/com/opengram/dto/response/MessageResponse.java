package com.opengram.dto.response;

import java.time.Instant;

public record MessageResponse(
    Long id,
    Long conversationId,
    UserSummary sender,
    String textContent,
    boolean isRead,
    Instant createdAt
) {}
