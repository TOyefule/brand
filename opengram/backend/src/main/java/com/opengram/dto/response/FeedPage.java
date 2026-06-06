package com.opengram.dto.response;

import java.time.Instant;
import java.util.List;

public record FeedPage(List<PostResponse> posts, Instant nextCursor, boolean hasMore) {}
