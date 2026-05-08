package com.opengram.websocket;

import com.opengram.dto.response.MessageResponse;
import com.opengram.service.MessagingService;
import com.opengram.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.messaging.handler.annotation.MessageMapping;
import org.springframework.messaging.handler.annotation.Payload;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Controller;

import java.security.Principal;
import java.util.Map;

@Controller
@RequiredArgsConstructor
public class ChatController {

    private final SimpMessagingTemplate broker;
    private final MessagingService messagingService;
    private final UserService userService;

    @MessageMapping("/chat.send")
    public void sendMessage(@Payload ChatMessage payload, Principal principal) {
        Long senderId = userService.findByUsername(principal.getName()).getId();
        MessageResponse msg = messagingService.sendMessage(senderId, payload.recipientId(), payload.text());

        // Push to sender
        broker.convertAndSendToUser(principal.getName(), "/queue/messages", msg);
        // Push to recipient
        String recipientUsername = userService.findById(payload.recipientId()).getUsername();
        broker.convertAndSendToUser(recipientUsername, "/queue/messages", msg);
    }

    @MessageMapping("/chat.typing")
    public void typing(@Payload TypingEvent payload, Principal principal) {
        String recipientUsername = userService.findById(payload.recipientId()).getUsername();
        broker.convertAndSendToUser(recipientUsername, "/queue/typing",
            Map.of("username", principal.getName(), "typing", payload.typing()));
    }

    @MessageMapping("/chat.read")
    public void markRead(@Payload ReadEvent payload, Principal principal) {
        Long userId = userService.findByUsername(principal.getName()).getId();
        messagingService.markRead(payload.conversationId(), userId);
        // Notify the other participant that messages were read
        broker.convertAndSendToUser(
            userService.findById(payload.otherUserId()).getUsername(),
            "/queue/read",
            Map.of("conversationId", payload.conversationId(), "readerUsername", principal.getName())
        );
    }

    public record ChatMessage(Long recipientId, String text) {}
    public record TypingEvent(Long recipientId, boolean typing) {}
    public record ReadEvent(Long conversationId, Long otherUserId) {}
}
