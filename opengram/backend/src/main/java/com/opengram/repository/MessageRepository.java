package com.opengram.repository;

import com.opengram.model.Message;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Slice;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.Instant;

public interface MessageRepository extends JpaRepository<Message, Long> {
    Slice<Message> findByConversationIdAndCreatedAtBeforeOrderByCreatedAtDesc(
        Long conversationId, Instant cursor, Pageable pageable
    );
    Slice<Message> findByConversationIdOrderByCreatedAtDesc(
        Long conversationId, Pageable pageable
    );
}
