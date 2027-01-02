package com.middleware.lab3.exception;

/**
 * Custom exception for Minimax API errors.
 * Contains HTTP status code and response body for debugging.
 */
public class MinimaxApiException extends RuntimeException {

    private final int statusCode;
    private final String responseBody;

    public MinimaxApiException(int statusCode, String responseBody, String message) {
        super(message);
        this.statusCode = statusCode;
        this.responseBody = responseBody;
    }

    public MinimaxApiException(int statusCode, String responseBody, String message, Throwable cause) {
        super(message, cause);
        this.statusCode = statusCode;
        this.responseBody = responseBody;
    }

    public int getStatusCode() {
        return statusCode;
    }

    public String getResponseBody() {
        return responseBody;
    }

    @Override
    public String toString() {
        return "MinimaxApiException{" +
                "statusCode=" + statusCode +
                ", message=" + getMessage() +
                ", responseBody=" + responseBody +
                '}';
    }
}
