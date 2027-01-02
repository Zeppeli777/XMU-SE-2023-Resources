package com.middleware.lab3.dto.response;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/**
 * Full response from the Minimax chat completion API.
 *
 * @param id           Unique identifier for this completion
 * @param choices      List of completion choices
 * @param usage        Token usage statistics
 * @param error        Error information if request failed
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public record ChatResponse(
        @JsonProperty("id")
        String id,

        @JsonProperty("choices")
        List<Choice> choices,

        @JsonProperty("usage")
        Usage usage,

        @JsonProperty("error")
        ErrorInfo error
) {
    /**
     * Inner class for error information.
     */
    @JsonIgnoreProperties(ignoreUnknown = true)
    public record ErrorInfo(
            @JsonProperty("code")
            String code,

            @JsonProperty("message")
            String message
    ) {
    }

    /**
     * Checks if the response contains an error.
     */
    public boolean hasError() {
        return error != null;
    }

    /**
     * Gets the first choice's message content, or null if no choices.
     */
    public String getFirstContent() {
        if (choices == null || choices.isEmpty()) {
            return null;
        }
        return choices.get(0).message().content();
    }
}
