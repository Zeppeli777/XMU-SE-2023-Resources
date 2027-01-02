package llm

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type Client struct {
	httpClient *http.Client
}

func NewClient() *Client {
	return &Client{
		// Reasoning models such as Kimi K2.5 can take longer than a short chat request,
		// especially when producing source files and a full report.
		httpClient: &http.Client{Timeout: 180 * time.Second},
	}
}

func (c *Client) Chat(ctx context.Context, cfg Config, messages []Message) (string, error) {
	if strings.TrimSpace(cfg.Provider) == "" || cfg.Provider == "mock" {
		return "", fmt.Errorf("llm provider is mock; remote chat is disabled")
	}
	if strings.TrimSpace(cfg.BaseURL) == "" {
		return "", fmt.Errorf("llm base url is empty")
	}
	if strings.TrimSpace(cfg.APIKey) == "" {
		return "", fmt.Errorf("llm api key is empty")
	}
	if strings.TrimSpace(cfg.Model) == "" {
		return "", fmt.Errorf("llm model is empty")
	}

	payload := map[string]any{
		"model":    cfg.Model,
		"messages": messages,
	}

	body, err := json.Marshal(payload)
	if err != nil {
		return "", err
	}

	endpoint := strings.TrimRight(cfg.BaseURL, "/") + "/chat/completions"
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, endpoint, bytes.NewReader(body))
	if err != nil {
		return "", err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer "+cfg.APIKey)

	resp, err := c.httpClient.Do(req)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()

	respBody, err := io.ReadAll(resp.Body)
	if err != nil {
		return "", err
	}
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return "", fmt.Errorf("llm request failed: %s", strings.TrimSpace(string(respBody)))
	}

	var decoded struct {
		Choices []struct {
			Message struct {
				Content string `json:"content"`
			} `json:"message"`
		} `json:"choices"`
		Error *struct {
			Message string `json:"message"`
		} `json:"error"`
	}
	if err := json.Unmarshal(respBody, &decoded); err != nil {
		return "", err
	}
	if decoded.Error != nil && strings.TrimSpace(decoded.Error.Message) != "" {
		return "", fmt.Errorf("llm error: %s", decoded.Error.Message)
	}
	if len(decoded.Choices) == 0 {
		return "", fmt.Errorf("llm response contained no choices")
	}

	content := strings.TrimSpace(decoded.Choices[0].Message.Content)
	if content == "" {
		return "", fmt.Errorf("llm response content is empty")
	}
	return content, nil
}
