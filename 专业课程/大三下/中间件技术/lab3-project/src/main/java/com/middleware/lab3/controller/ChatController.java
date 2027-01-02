package com.middleware.lab3.controller;

import com.middleware.lab3.service.MinimaxService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * REST controller for chat endpoints.
 * Provides code generation and general chat functionality via Minimax AI.
 */
@RestController
@RequestMapping("/api/chat")
@CrossOrigin(origins = "*")
public class ChatController {

    private static final Logger log = LoggerFactory.getLogger(ChatController.class);

    private final MinimaxService minimaxService;

    public ChatController(MinimaxService minimaxService) {
        this.minimaxService = minimaxService;
    }

    /**
     * Code generation endpoint.
     * Accepts a prompt and returns generated code.
     */
    @PostMapping("/code")
    public ResponseEntity<Map<String, Object>> generateCode(@RequestBody Map<String, String> request) {
        long startTime = System.currentTimeMillis();

        String prompt = request.get("prompt");
        if (prompt == null || prompt.isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Prompt is required", "success", false));
        }

        log.info("Code generation request received: {}", prompt);

        try {
            String code = minimaxService.generateCode(prompt);
            long duration = System.currentTimeMillis() - startTime;

            return ResponseEntity.ok(Map.of(
                    "success", true,
                    "result", code,
                    "duration", duration,
                    "mode", "code"
            ));
        } catch (Exception e) {
            long duration = System.currentTimeMillis() - startTime;
            log.error("Code generation failed", e);

            return ResponseEntity.internalServerError()
                    .body(Map.of(
                            "success", false,
                            "error", e.getMessage(),
                            "duration", duration,
                            "mode", "code"
                    ));
        }
    }

    /**
     * General chat endpoint.
     * Accepts a question/prompt and returns an AI response.
     */
    @PostMapping("/general")
    public ResponseEntity<Map<String, Object>> generalChat(@RequestBody Map<String, String> request) {
        long startTime = System.currentTimeMillis();

        String prompt = request.get("prompt");
        if (prompt == null || prompt.isBlank()) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", "Prompt is required", "success", false));
        }

        log.info("General chat request received: {}", prompt);

        try {
            String response = minimaxService.generalChat(prompt);
            long duration = System.currentTimeMillis() - startTime;

            return ResponseEntity.ok(Map.of(
                    "success", true,
                    "result", response,
                    "duration", duration,
                    "mode", "general"
            ));
        } catch (Exception e) {
            long duration = System.currentTimeMillis() - startTime;
            log.error("General chat failed", e);

            return ResponseEntity.internalServerError()
                    .body(Map.of(
                            "success", false,
                            "error", e.getMessage(),
                            "duration", duration,
                            "mode", "general"
                    ));
        }
    }

    /**
     * Health check endpoint.
     * Returns the service status and configuration validity.
     */
    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> healthCheck() {
        boolean configured = minimaxService.isConfigured();

        if (configured) {
            return ResponseEntity.ok(Map.of(
                    "status", "UP",
                    "service", "minimax-assistant",
                    "configured", true
            ));
        } else {
            return ResponseEntity.ok(Map.of(
                    "status", "DOWN",
                    "service", "minimax-assistant",
                    "configured", false,
                    "message", "Minimax API is not properly configured"
            ));
        }
    }
}
