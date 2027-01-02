package com.middleware.lab3.dto.response;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.middleware.lab3.dto.request.Message;

/**
 * A completion choice from the API response.
 *
 * @param index        Index of this choice
 * @param message      The generated message
 * @param finishReason Reason for completion (stop, length, etc.)
 */
public record Choice(
        @JsonProperty("index")
        Integer index,

        @JsonProperty("message")
        Message message,

        @JsonProperty("finish_reason")
        String finishReason
) {
}
