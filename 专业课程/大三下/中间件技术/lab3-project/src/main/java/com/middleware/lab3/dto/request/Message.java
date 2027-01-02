package com.middleware.lab3.dto.request;

import com.fasterxml.jackson.annotation.JsonProperty;

/**
 * Immutable message record for chat requests.
 * Uses Java 21 record feature for clean, immutable DTOs.
 *
 * @param role    The role of the message sender (system/user/assistant)
 * @param content The content of the message
 */
public record Message(
        @JsonProperty("role")
        String role,

        @JsonProperty("content")
        String content
) {
    /**
     * Factory method to create a system message.
     */
    public static Message system(String content) {
        return new Message("system", content);
    }

    /**
     * Factory method to create a user message.
     */
    public static Message user(String content) {
        return new Message("user", content);
    }

    /**
     * Factory method to create an assistant message.
     */
    public static Message assistant(String content) {
        return new Message("assistant", content);
    }
}
