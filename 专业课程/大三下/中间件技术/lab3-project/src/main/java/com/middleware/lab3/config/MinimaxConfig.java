package com.middleware.lab3.config;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;
import org.springframework.validation.annotation.Validated;

/**
 * Configuration properties for Minimax API integration.
 * Loaded from application.yml under 'minimax' prefix.
 */
@Component
@ConfigurationProperties(prefix = "minimax")
@Validated
public class MinimaxConfig {

    /**
     * Minimax API key for authentication.
     */
    @NotBlank(message = "Minimax API key is required")
    private String apiKey;

    /**
     * Minimax Group ID for API requests.
     */
    @NotBlank(message = "Minimax Group ID is required")
    private String groupId;

    /**
     * Base URL for Minimax API endpoint.
     */
    @NotBlank(message = "Minimax base URL is required")
    private String baseUrl;

    /**
     * Default model to use for completions.
     */
    @NotBlank(message = "Minimax model is required")
    private String model;

    /**
     * Connection timeout in milliseconds.
     */
    @Positive(message = "Connect timeout must be positive")
    private int connectTimeout = 30000;

    /**
     * Read timeout in milliseconds.
     */
    @Positive(message = "Read timeout must be positive")
    private int readTimeout = 60000;

    // Getters and setters

    public String getApiKey() {
        return apiKey;
    }

    public void setApiKey(String apiKey) {
        this.apiKey = apiKey;
    }

    public String getGroupId() {
        return groupId;
    }

    public void setGroupId(String groupId) {
        this.groupId = groupId;
    }

    public String getBaseUrl() {
        return baseUrl;
    }

    public void setBaseUrl(String baseUrl) {
        this.baseUrl = baseUrl;
    }

    public String getModel() {
        return model;
    }

    public void setModel(String model) {
        this.model = model;
    }

    public int getConnectTimeout() {
        return connectTimeout;
    }

    public void setConnectTimeout(int connectTimeout) {
        this.connectTimeout = connectTimeout;
    }

    public int getReadTimeout() {
        return readTimeout;
    }

    public void setReadTimeout(int readTimeout) {
        this.readTimeout = readTimeout;
    }

    /**
     * Validates the configuration at startup.
     * Throws IllegalStateException if configuration is invalid.
     */
    public void validate() {
        if (apiKey == null || apiKey.isBlank()) {
            throw new IllegalStateException("Minimax API key is not configured");
        }
        if (groupId == null || groupId.isBlank()) {
            throw new IllegalStateException("Minimax Group ID is not configured");
        }
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalStateException("Minimax base URL is not configured");
        }
        if (model == null || model.isBlank()) {
            throw new IllegalStateException("Minimax model is not configured");
        }
    }

    @Override
    public String toString() {
        return "MinimaxConfig{" +
                "baseUrl='" + baseUrl + '\'' +
                ", model='" + model + '\'' +
                ", connectTimeout=" + connectTimeout +
                ", readTimeout=" + readTimeout +
                '}';
    }
}
