package com.opengram.repository;

import com.opengram.model.Conversation;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface ConversationRepository extends JpaRepository<Conversation, Long> {

    @Query("""
        SELECT c FROM Conversation c
        WHERE (c.user1.id = :uid OR c.user2.id = :uid)
        ORDER BY c.updatedAt DESC
        """)
    List<Conversation> findByParticipant(@Param("uid") Long userId);

    @Query("""
        SELECT c FROM Conversation c
        WHERE (c.user1.id = :a AND c.user2.id = :b)
           OR (c.user1.id = :b AND c.user2.id = :a)
        """)
    Optional<Conversation> findBetween(@Param("a") Long userA, @Param("b") Long userB);
}
