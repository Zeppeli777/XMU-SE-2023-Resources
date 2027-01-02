package llm

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
)

type Config struct {
	Provider string `json:"provider"`
	BaseURL  string `json:"baseUrl"`
	APIKey   string `json:"-"`
	Model    string `json:"model"`
}

type Status struct {
	Provider         string `json:"provider"`
	BaseURL          string `json:"baseUrl,omitempty"`
	Model            string `json:"model"`
	APIKeyConfigured bool   `json:"apiKeyConfigured"`
	ConfigPath       string `json:"configPath,omitempty"`
}

func LoadConfig(provider, baseURL, apiKey, model string) Config {
	provider = strings.TrimSpace(provider)
	baseURL = strings.TrimSpace(baseURL)
	apiKey = strings.TrimSpace(apiKey)
	model = strings.TrimSpace(model)

	if provider == "" {
		provider = getenv("LLM_PROVIDER", "mock")
	}
	if baseURL == "" {
		baseURL = getenv("LLM_BASE_URL", defaultBaseURL(provider))
	}
	if apiKey == "" {
		apiKey = os.Getenv("LLM_API_KEY")
	}
	if model == "" {
		model = getenv("LLM_MODEL", defaultModel(provider))
	}
	return Config{
		Provider: provider,
		BaseURL:  baseURL,
		APIKey:   apiKey,
		Model:    model,
	}
}

func (c Config) Safe() Config {
	c.APIKey = ""
	return c
}

func (c Config) Status(configPath string) Status {
	return Status{
		Provider:         c.Provider,
		BaseURL:          c.BaseURL,
		Model:            c.Model,
		APIKeyConfigured: strings.TrimSpace(c.APIKey) != "",
		ConfigPath:       strings.TrimSpace(configPath),
	}
}

func ResolveConfig(configPath, provider, baseURL, apiKey, model string) (Config, error) {
	fileCfg, err := LoadConfigFile(configPath)
	if err != nil {
		return Config{}, err
	}

	if strings.TrimSpace(provider) == "" {
		provider = fileCfg.Provider
	}
	if strings.TrimSpace(baseURL) == "" {
		baseURL = fileCfg.BaseURL
	}
	if strings.TrimSpace(apiKey) == "" {
		apiKey = fileCfg.APIKey
	}
	if strings.TrimSpace(model) == "" {
		model = fileCfg.Model
	}

	return LoadConfig(provider, baseURL, apiKey, model), nil
}

func LoadConfigFile(path string) (Config, error) {
	path = strings.TrimSpace(path)
	if path == "" {
		return Config{}, nil
	}

	data, err := os.ReadFile(path)
	if err != nil {
		if os.IsNotExist(err) {
			return Config{}, nil
		}
		return Config{}, err
	}

	var cfg struct {
		Provider string `json:"provider"`
		BaseURL  string `json:"baseUrl"`
		APIKey   string `json:"apiKey"`
		Model    string `json:"model"`
	}
	if err := json.Unmarshal(data, &cfg); err != nil {
		return Config{}, err
	}

	return Config{
		Provider: strings.TrimSpace(cfg.Provider),
		BaseURL:  strings.TrimSpace(cfg.BaseURL),
		APIKey:   strings.TrimSpace(cfg.APIKey),
		Model:    strings.TrimSpace(cfg.Model),
	}, nil
}

func SaveConfigFile(path string, cfg Config) error {
	path = strings.TrimSpace(path)
	if path == "" {
		return nil
	}

	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}

	payload := struct {
		Provider string `json:"provider"`
		BaseURL  string `json:"baseUrl,omitempty"`
		APIKey   string `json:"apiKey,omitempty"`
		Model    string `json:"model,omitempty"`
	}{
		Provider: strings.TrimSpace(cfg.Provider),
		BaseURL:  strings.TrimSpace(cfg.BaseURL),
		APIKey:   strings.TrimSpace(cfg.APIKey),
		Model:    strings.TrimSpace(cfg.Model),
	}

	data, err := json.MarshalIndent(payload, "", "  ")
	if err != nil {
		return err
	}
	data = append(data, '\n')
	return os.WriteFile(path, data, 0o600)
}

func defaultBaseURL(provider string) string {
	switch provider {
	case "moonshot":
		return "https://api.moonshot.ai/v1"
	case "minimax":
		return "https://api.minimax.chat/v1"
	default:
		return ""
	}
}

func defaultModel(provider string) string {
	switch provider {
	case "moonshot":
		return "moonshot-v1-8k"
	case "minimax":
		return "abab6.5s-chat"
	case "mock", "":
		return "mock-agent"
	default:
		return ""
	}
}

func getenv(key, fallback string) string {
	value := os.Getenv(key)
	if value == "" {
		return fallback
	}
	return value
}
