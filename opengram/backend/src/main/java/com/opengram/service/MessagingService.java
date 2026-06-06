package com.opengram.service;

import com.opengram.dto.response.ConversationResponse;
import com.opengram.dto.response.MessagePage;
import com.opengram.dto.response.MessageResponse;
import com.opengram.dto.response.UserSummary;
import com.opengram.model.Conversation;
import com.opengram.model.Message;
import com.opengram.model.User;
import com.opengram.repository.ConversationRepository;
import com.opengram.repository.MessageRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;

@Service
@RequiredArgsConstructor
public class MessagingService {

    private final ConversationRepository conversationRepository;
    private final MessageRepository messageRepository;
    private final UserService userService;

    public List<ConversationResponse> getInbox(Long userId) {
        return conversationRepository.findByParticipant(userId).stream()
            .map(c -> toConversationResponse(c, userId))
            .toList();
    }

    @Transactional
    public MessageResponse sendMessage(Long senderId, Long recipientId, String text) {
        User sender = userService.findById(senderId);
        User recipient = userService.findById(recipientId);
        Conversation conv = conversationRepository.findBetween(senderId, recipientId)
            .orElseGet(() -> {
                Conversation c = new Conversation();
                c.setUser1(sender);
                c.setUser2(recipient);
                return conversationRepository.save(c);
            });

        Message msg = new Message();
        msg.setConversation(conv);
        msg.setSender(sender);
        msg.setTextContent(text);
        messageRepository.save(msg);

        conv.setLastMessagePreview(text.length() > 100 ? text.substring(0, 100) + "…" : text);
        conv.setUpdatedAt(Instant.now());
        conversationRepository.save(conv);

        return toMessageResponse(msg);
    }

    public MessagePage getMessages(Long conversationId, Long userId, Instant cursor, int size) {
        // Verify user is a participant
        Conversation conv = conversationRepository.findById(conversationId).orElseThrow();
        if (!conv.getUser1().getId().equals(userId) && !conv.getUser2().getId().equals(userId)) {
            throw new SecurityException("Not a participant");
        }
        Slice<Message> slice;
        if (cursor != null) {
            slice = messageRepository.findByConversationIdAndCreatedAtBeforeOrderByCreatedAtDesc(
                conversationId, cursor, PageRequest.of(0, size));
        } else {
            slice = messageRepository.findByConversationIdOrderByCreatedAtDesc(
                conversationId, PageRequest.of(0, size));
        }
        List<MessageResponse> messages = slice.getContent().stream()
            .map(this::toMessageResponse)
            .toList();
        Instant nextCursor = messages.isEmpty() ? null :
            slice.getContent().get(slice.getContent().size() - 1).getCreatedAt();
        return new MessagePage(messages, nextCursor, slice.hasNext());
    }

    @Transactional
    public void markRead(Long conversationId, Long userId) {
        Conversation conv = conversationRepository.findById(conversationId).orElseThrow();
        conv.getMessages().stream()
            .filter(m -> !m.getSender().getId().equals(userId) && !m.isRead())
            .forEach(m -> m.setRead(true));
    }

    private ConversationResponse toConversationResponse(Conversation c, Long viewerId) {
        User other = c.getUser1().getId().equals(viewerId) ? c.getUser2() : c.getUser1();
        return new ConversationResponse(
            c.getId(),
            new UserSummary(other.getId(), other.getUsername(), other.getAvatarUrl()),
            c.getLastMessagePreview(),
            c.getUpdatedAt()
        );
    }

    private MessageResponse toMessageResponse(Message m) {
        User s = m.getSender();
        return new MessageResponse(
            m.getId(),
            m.getConversation().getId(),
            new UserSummary(s.getId(), s.getUsername(), s.getAvatarUrl()),
            m.getTextContent(),
            m.isRead(),
            m.getCreatedAt()
        );
    }
}
