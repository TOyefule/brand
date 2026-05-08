package com.opengram.dto.response;

import java.time.Instant;
import java.util.List;

public record MessagePage(List<MessageResponse> messages, Instant nextCursor, boolean hasMore) {}
