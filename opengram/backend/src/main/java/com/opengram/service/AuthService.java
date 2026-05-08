package com.opengram.service;

import com.opengram.dto.request.LoginRequest;
import com.opengram.dto.request.RegisterRequest;
import com.opengram.dto.response.AuthResponse;
import com.opengram.dto.response.UserSummary;
import com.opengram.model.User;
import com.opengram.repository.UserRepository;
import com.opengram.security.JwtTokenProvider;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AuthService {

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtTokenProvider tokenProvider;
    private final AuthenticationManager authManager;

    @Transactional
    public AuthResponse register(RegisterRequest req) {
        if (userRepository.existsByUsername(req.username())) {
            throw new IllegalArgumentException("Username already taken");
        }
        if (userRepository.existsByEmail(req.email())) {
            throw new IllegalArgumentException("Email already registered");
        }
        User user = new User();
        user.setUsername(req.username());
        user.setEmail(req.email());
        user.setPasswordHash(passwordEncoder.encode(req.password()));
        userRepository.save(user);
        String token = tokenProvider.generate(user.getUsername());
        return new AuthResponse(token, toSummary(user));
    }

    public AuthResponse login(LoginRequest req) {
        // support login with either username or email
        String username = userRepository.findByEmail(req.usernameOrEmail())
            .map(User::getUsername)
            .orElse(req.usernameOrEmail());
        authManager.authenticate(new UsernamePasswordAuthenticationToken(username, req.password()));
        User user = userRepository.findByUsername(username).orElseThrow();
        String token = tokenProvider.generate(username);
        return new AuthResponse(token, toSummary(user));
    }

    private UserSummary toSummary(User user) {
        return new UserSummary(user.getId(), user.getUsername(), user.getAvatarUrl());
    }
}
