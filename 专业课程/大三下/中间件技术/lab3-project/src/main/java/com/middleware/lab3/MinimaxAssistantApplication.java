package com.middleware.lab3;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

/**
 * Main application class for Minimax Assistant.
 * A web service that integrates with Minimax AI API for code generation and intelligent Q&A.
 */
@SpringBootApplication
@EnableConfigurationProperties
public class MinimaxAssistantApplication {

    public static void main(String[] args) {
        SpringApplication.run(MinimaxAssistantApplication.class, args);
    }
}
