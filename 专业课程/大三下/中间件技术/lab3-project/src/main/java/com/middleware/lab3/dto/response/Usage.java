package com.middleware.lab3.dto.response;

import com.fasterxml.jackson.annotation.JsonProperty;

/**
 * Token usage statistics from the API response.
 *
 * @param promptTokens     Number of tokens in the prompt
 * @param completionTokens Number of tokens in the completion
 * @param totalTokens      Total tokens used
 */
public record Usage(
        @JsonProperty("prompt_tokens")
        Integer promptTokens,

        @JsonProperty("completion_tokens")
        Integer completionTokens,

        @JsonProperty("total_tokens")
        Integer totalTokens
) {
}
