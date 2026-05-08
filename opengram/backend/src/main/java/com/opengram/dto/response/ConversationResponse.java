package com.opengram.dto.response;

import java.time.Instant;

public record ConversationResponse(
    Long id,
    UserSummary otherUser,
    String lastMessagePreview,
    Instant updatedAt
) {}
