package com.opengram.controller;

import com.opengram.dto.response.ConversationResponse;
import com.opengram.dto.response.MessagePage;
import com.opengram.service.MessagingService;
import com.opengram.service.UserService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.List;

@RestController
@RequestMapping("/api/conversations")
@RequiredArgsConstructor
public class ConversationController {

    private final MessagingService messagingService;
    private final UserService userService;

    @GetMapping
    public ResponseEntity<List<ConversationResponse>> getInbox(
        @AuthenticationPrincipal UserDetails principal
    ) {
        return ResponseEntity.ok(messagingService.getInbox(id(principal)));
    }

    @GetMapping("/{id}/messages")
    public ResponseEntity<MessagePage> getMessages(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal,
        @RequestParam(required = false) String cursor,
        @RequestParam(defaultValue = "20") int size
    ) {
        Instant cursorInstant = cursor != null ? Instant.parse(cursor) : null;
        return ResponseEntity.ok(messagingService.getMessages(id, id(principal), cursorInstant, Math.min(size, 50)));
    }

    @PostMapping("/{id}/read")
    public ResponseEntity<Void> markRead(
        @PathVariable Long id,
        @AuthenticationPrincipal UserDetails principal
    ) {
        messagingService.markRead(id, id(principal));
        return ResponseEntity.ok().build();
    }

    private Long id(UserDetails principal) {
        return userService.findByUsername(principal.getUsername()).getId();
    }
}
