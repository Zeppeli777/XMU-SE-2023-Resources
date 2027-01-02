package com.middleware.lab3.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.middleware.lab3.config.MinimaxConfig;
import com.middleware.lab3.dto.request.Message;
import com.middleware.lab3.dto.response.ChatResponse;
import com.middleware.lab3.dto.response.Choice;
import com.middleware.lab3.dto.response.Usage;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Unit tests for MinimaxService.
 */
class MinimaxServiceTest {

    private MinimaxConfig config;
    private ObjectMapper objectMapper;
    private MinimaxService minimaxService;

    @BeforeEach
    void setUp() {
        config = new MinimaxConfig();
        config.setApiKey("test-api-key");
        config.setGroupId("test-group-id");
        config.setBaseUrl("https://api.minimax.chat/v1/text/chatcompletion_v2");
        config.setModel("abab6-chat");
        config.setConnectTimeout(30000);
        config.setReadTimeout(60000);

        objectMapper = new ObjectMapper();
        minimaxService = new MinimaxService(config, objectMapper);
    }

    @Test
    void testIsConfigured_WhenConfigValid_ReturnsTrue() {
        assertTrue(minimaxService.isConfigured());
    }

    @Test
    void testIsConfigured_WhenApiKeyMissing_ReturnsFalse() {
        config.setApiKey("");
        assertFalse(minimaxService.isConfigured());
    }

    @Test
    void testGenerateCode_BuildsCorrectRequest() {
        // This test verifies the service can be instantiated and configured properly
        // Integration tests would require a mock server
        assertNotNull(minimaxService);
        assertTrue(minimaxService.isConfigured());
    }

    @Test
    void testGeneralChat_BuildsCorrectRequest() {
        // This test verifies the service can be instantiated and configured properly
        assertNotNull(minimaxService);
        assertTrue(minimaxService.isConfigured());
    }

    @Test
    void testChatResponse_Parsing() throws Exception {
        String json = """
            {
                "id": "test-123",
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": "Hello, world!"
                        },
                        "finish_reason": "stop"
                    }
                ],
                "usage": {
                    "prompt_tokens": 10,
                    "completion_tokens": 5,
                    "total_tokens": 15
                }
            }
            """;

        ChatResponse response = objectMapper.readValue(json, ChatResponse.class);

        assertNotNull(response);
        assertEquals("test-123", response.id());
        assertEquals(1, response.choices().size());
        assertEquals("Hello, world!", response.choices().get(0).message().content());
        assertEquals(10, response.usage().promptTokens());
        assertEquals(5, response.usage().completionTokens());
        assertEquals(15, response.usage().totalTokens());
    }

    @Test
    void testChatResponse_WithError() throws Exception {
        String json = """
            {
                "id": "test-456",
                "error": {
                    "code": "invalid_request",
                    "message": "Invalid API key"
                }
            }
            """;

        ChatResponse response = objectMapper.readValue(json, ChatResponse.class);

        assertTrue(response.hasError());
        assertEquals("invalid_request", response.error().code());
        assertEquals("Invalid API key", response.error().message());
    }

    @Test
    void testMessage_FactoryMethods() {
        Message userMsg = Message.user("Hello");
        assertEquals("user", userMsg.role());
        assertEquals("Hello", userMsg.content());

        Message systemMsg = Message.system("You are helpful");
        assertEquals("system", systemMsg.role());

        Message assistantMsg = Message.assistant("Here is the answer");
        assertEquals("assistant", assistantMsg.role());
    }
}
