package com.opengram.dto.request;

import jakarta.validation.constraints.Size;

public record UpdateProfileRequest(
    @Size(max = 150) String bio,
    String websiteUrl
) {}
