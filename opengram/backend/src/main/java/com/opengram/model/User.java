package com.opengram.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Getter;
import lombok.Setter;
import org.hibernate.annotations.CreationTimestamp;

import java.time.Instant;
import java.util.HashSet;
import java.util.Set;

@Entity
@Table(name = "users", indexes = {
    @Index(columnList = "username", unique = true),
    @Index(columnList = "email", unique = true)
})
@Getter @Setter
public class User {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 30)
    @Pattern(regexp = "^[a-zA-Z0-9_]{3,30}$")
    private String username;

    @Column(nullable = false, unique = true)
    private String email;

    @Column(nullable = false)
    private String passwordHash;

    @Size(max = 150)
    private String bio;

    private String avatarUrl;

    private String websiteUrl;

    @CreationTimestamp
    private Instant createdAt;

    @OneToMany(mappedBy = "follower", fetch = FetchType.LAZY)
    private Set<Follow> following = new HashSet<>();

    @OneToMany(mappedBy = "following", fetch = FetchType.LAZY)
    private Set<Follow> followers = new HashSet<>();
}
