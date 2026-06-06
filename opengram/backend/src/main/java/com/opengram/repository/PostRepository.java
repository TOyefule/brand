package com.opengram.repository;

import com.opengram.model.Post;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.List;

public interface PostRepository extends JpaRepository<Post, Long> {

    List<Post> findByUserIdOrderByCreatedAtDesc(Long userId);

    // Cursor-based feed: posts from followed users, older than cursor
    @Query("""
        SELECT p FROM Post p
        WHERE p.user.id IN (
            SELECT f.following.id FROM Follow f WHERE f.follower.id = :userId
        )
        AND (:cursor IS NULL OR p.createdAt < :cursor)
        ORDER BY p.createdAt DESC
        """)
    Slice<Post> findFeedForUser(
        @Param("userId") Long userId,
        @Param("cursor") Instant cursor,
        Pageable pageable
    );

    long countByUserId(Long userId);
}
