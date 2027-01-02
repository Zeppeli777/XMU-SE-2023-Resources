package com.middleware.lab3.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.middleware.lab3.config.MinimaxConfig;
import com.middleware.lab3.dto.request.ChatRequest;
import com.middleware.lab3.dto.request.Message;
import com.middleware.lab3.dto.response.ChatResponse;
import com.middleware.lab3.exception.MinimaxApiException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.List;

/**
 * Service for interacting with the Minimax AI API.
 * Uses Java's native HttpClient (Java 11+) for HTTP communication.
 */
@Service
public class MinimaxService {

    private static final Logger log = LoggerFactory.getLogger(MinimaxService.class);

    /**
     * System prompt for code generation mode.
     */
    private static final String CODE_GENERATION_SYSTEM_PROMPT =
            "你是一个专业的编程助手。请根据用户的需求生成高质量的代码。" +
            "只返回代码，不要包含其他解释。如果需要多文件，请用注释说明文件分隔。" +
            "确保代码完整、可运行、遵循最佳实践。";

    /**
     * System prompt for general chat mode.
     */
    private static final String GENERAL_CHAT_SYSTEM_PROMPT =
            "你是一个友好的AI助手，可以回答各种问题。提供有用、准确、信息丰富的回答。";

    /**
     * Thread-local HttpClient for efficient use with virtual threads.
     * Each thread gets its own HttpClient instance.
     */
    private final ThreadLocal<HttpClient> httpClient;

    /**
     * Shared ObjectMapper for JSON serialization/deserialization.
     */
    private final ObjectMapper objectMapper;

    /**
     * Minimax configuration.
     */
    private final MinimaxConfig config;

    public MinimaxService(MinimaxConfig config, ObjectMapper objectMapper) {
        this.config = config;
        this.objectMapper = objectMapper;
        this.httpClient = ThreadLocal.withInitial(this::createHttpClient);
        log.info("MinimaxService initialized with config: {}", config);
    }

    /**
     * Creates a new HttpClient with configured timeouts.
     */
    private HttpClient createHttpClient() {
        return HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(config.getConnectTimeout()))
                .build();
    }

    /**
     * Generates code based on the given prompt.
     *
     * @param prompt User's code generation request
     * @return Generated code as a string
     * @throws MinimaxApiException if the API call fails
     */
    public String generateCode(String prompt) {
        log.info("Generating code for prompt: {}", prompt);

        List<Message> messages = List.of(
                Message.system(CODE_GENERATION_SYSTEM_PROMPT),
                Message.user(prompt)
        );

        ChatRequest request = ChatRequest.of(config.getModel(), messages);
        ChatResponse response = executeChatRequest(request);

        return response.getFirstContent();
    }

    /**
     * Performs general chat (Q&A) based on the given prompt.
     *
     * @param prompt User's question or request
     * @return AI response as a string
     * @throws MinimaxApiException if the API call fails
     */
    public String generalChat(String prompt) {
        log.info("General chat for prompt: {}", prompt);

        List<Message> messages = List.of(
                Message.system(GENERAL_CHAT_SYSTEM_PROMPT),
                Message.user(prompt)
        );

        ChatRequest request = ChatRequest.of(config.getModel(), messages);
        ChatResponse response = executeChatRequest(request);

        return response.getFirstContent();
    }

    /**
     * Executes a chat request to the Minimax API.
     *
     * @param chatRequest The chat request to send
     * @return Parsed ChatResponse
     * @throws MinimaxApiException if the request fails
     */
    public ChatResponse executeChatRequest(ChatRequest chatRequest) {
        try {
            // Serialize request to JSON
            String requestBody = objectMapper.writeValueAsString(chatRequest);
            log.debug("Request body: {}", requestBody);

            // Build HTTP request
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(config.getBaseUrl()))
                    .header("Authorization", "Bearer " + config.getApiKey())
                    .header("GroupId", config.getGroupId())
                    .header("Content-Type", "application/json")
                    .timeout(Duration.ofMillis(config.getReadTimeout()))
                    .POST(HttpRequest.BodyPublishers.ofString(requestBody))
                    .build();

            // Send request and receive response
            HttpClient client = httpClient.get();
            HttpResponse<String> response = client.send(request,
                    HttpResponse.BodyHandlers.ofString());

            int statusCode = response.statusCode();
            String responseBody = response.body();
            log.debug("Response status: {}, body: {}", statusCode, responseBody);

            // Handle HTTP errors
            if (statusCode != 200) {
                throw new MinimaxApiException(
                        statusCode,
                        responseBody,
                        "Minimax API returned error status: " + statusCode
                );
            }

            // Parse and return response
            return objectMapper.readValue(responseBody, ChatResponse.class);

        } catch (MinimaxApiException e) {
            throw e;
        } catch (java.net.http.HttpTimeoutException e) {
            log.error("Request timed out", e);
            throw new MinimaxApiException(408, null, "Request timed out: " + e.getMessage());
        } catch (java.net.ConnectException e) {
            log.error("Connection failed", e);
            throw new MinimaxApiException(503, null, "Connection failed: " + e.getMessage());
        } catch (JsonProcessingException e) {
            log.error("JSON parsing failed", e);
            throw new MinimaxApiException(500, null, "JSON parsing failed: " + e.getMessage());
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            log.error("Request was interrupted", e);
            throw new MinimaxApiException(500, null, "Request interrupted: " + e.getMessage());
        } catch (Exception e) {
            log.error("Unexpected error during API call", e);
            throw new MinimaxApiException(500, null, "Unexpected error: " + e.getMessage());
        }
    }

    /**
     * Checks if the service is properly configured.
     *
     * @return true if configuration is valid
     */
    public boolean isConfigured() {
        try {
            config.validate();
            return true;
        } catch (IllegalStateException e) {
            return false;
        }
    }
}
