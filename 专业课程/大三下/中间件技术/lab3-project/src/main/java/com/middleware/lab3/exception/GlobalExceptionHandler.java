package com.middleware.lab3.exception;

import com.middleware.lab3.exception.MinimaxApiException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.bind.support.WebExchangeBindException;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * Global exception handler for consistent error responses.
 * Provides unified error format across all endpoints.
 */
@RestControllerAdvice
public class GlobalExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    /**
     * Handles MinimaxApiException.
     */
    @ExceptionHandler(MinimaxApiException.class)
    public ResponseEntity<Map<String, Object>> handleMinimaxApiException(MinimaxApiException ex) {
        log.error("Minimax API error: {}", ex.getMessage());

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", LocalDateTime.now().toString());
        body.put("success", false);
        body.put("error", "Minimax API Error");
        body.put("message", ex.getMessage());
        body.put("statusCode", ex.getStatusCode());

        HttpStatus status = HttpStatus.valueOf(Math.min(ex.getStatusCode(), 599));
        return ResponseEntity.status(status).body(body);
    }

    /**
     * Handles validation errors.
     */
    @ExceptionHandler(WebExchangeBindException.class)
    public ResponseEntity<Map<String, Object>> handleValidationException(WebExchangeBindException ex) {
        log.error("Validation error: {}", ex.getMessage());

        String errors = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> error.getField() + ": " + error.getDefaultMessage())
                .collect(Collectors.joining(", "));

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", LocalDateTime.now().toString());
        body.put("success", false);
        body.put("error", "Validation Error");
        body.put("message", errors);
        body.put("statusCode", 400);

        return ResponseEntity.badRequest().body(body);
    }

    /**
     * Handles illegal argument exceptions.
     */
    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<Map<String, Object>> handleIllegalArgumentException(IllegalArgumentException ex) {
        log.error("Illegal argument: {}", ex.getMessage());

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", LocalDateTime.now().toString());
        body.put("success", false);
        body.put("error", "Bad Request");
        body.put("message", ex.getMessage());
        body.put("statusCode", 400);

        return ResponseEntity.badRequest().body(body);
    }

    /**
     * Handles all other unhandled exceptions.
     */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<Map<String, Object>> handleGenericException(Exception ex) {
        log.error("Unexpected error", ex);

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", LocalDateTime.now().toString());
        body.put("success", false);
        body.put("error", "Internal Server Error");
        body.put("message", "An unexpected error occurred");
        body.put("statusCode", 500);

        return ResponseEntity.internalServerError().body(body);
    }
}
