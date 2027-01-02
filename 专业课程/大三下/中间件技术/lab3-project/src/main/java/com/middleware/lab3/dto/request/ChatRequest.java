package com.middleware.lab3.dto.request;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

import java.util.List;

/**
 * Request payload for Minimax chat completion API.
 *
 * @param model       The model to use for completion
 * @param messages    List of conversation messages
 * @param temperature Sampling temperature (0.0 - 1.0)
 */
public record ChatRequest(
        @NotBlank(message = "Model is required")
        @JsonProperty("model")
        String model,

        @NotNull(message = "Messages are required")
        @JsonProperty("messages")
        List<Message> messages,

        @Positive(message = "Temperature must be positive")
        @JsonProperty("temperature")
        Double temperature
) {
    /**
     * Default temperature if not specified.
     */
    public static final double DEFAULT_TEMPERATURE = 0.7;

    /**
     * Creates a ChatRequest with default temperature.
     */
    public static ChatRequest of(String model, List<Message> messages) {
        return new ChatRequest(model, messages, DEFAULT_TEMPERATURE);
    }

    /**
     * Creates a ChatRequest with custom temperature.
     */
    public static ChatRequest of(String model, List<Message> messages, double temperature) {
        return new ChatRequest(model, messages, temperature);
    }
}
