package tests

import (
	"path/filepath"
	"testing"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/llm"
)

func TestRuntimeStatusHidesAPIKeyAndAllowsKVDisabled(t *testing.T) {
	t.Parallel()

	eng := engine.New(engine.Config{
		KVEnabled: false,
		LLM: llm.Config{
			Provider: "moonshot",
			BaseURL:  "https://api.moonshot.cn/v1",
			APIKey:   "secret",
			Model:    "moonshot-v1-8k",
		},
	})

	status := eng.RuntimeStatus()
	if status.KVEnabled {
		t.Fatalf("expected kv integration disabled by default")
	}
	if !status.LLM.APIKeyConfigured {
		t.Fatalf("runtime status should indicate api key is configured")
	}
	if status.LLM.Provider != "moonshot" {
		t.Fatalf("expected moonshot provider, got %q", status.LLM.Provider)
	}

	services := eng.ListServices()
	if len(services) != 1 || services[0].Online {
		t.Fatalf("expected disabled kv service status, got %#v", services)
	}
}

func TestLLMProviderDefaults(t *testing.T) {
	t.Parallel()

	moonshot := llm.LoadConfig("moonshot", "", "k", "")
	if moonshot.BaseURL != "https://api.moonshot.ai/v1" {
		t.Fatalf("unexpected moonshot base url: %q", moonshot.BaseURL)
	}
	if moonshot.Model != "moonshot-v1-8k" {
		t.Fatalf("unexpected moonshot model: %q", moonshot.Model)
	}

	minimax := llm.LoadConfig("minimax", "", "k", "")
	if minimax.BaseURL != "https://api.minimax.chat/v1" {
		t.Fatalf("unexpected minimax base url: %q", minimax.BaseURL)
	}
	if minimax.Model != "abab6.5s-chat" {
		t.Fatalf("unexpected minimax model: %q", minimax.Model)
	}
}

func TestLLMConfigFileRoundTripAndResolve(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "llm.local.json")
	original := llm.Config{
		Provider: "openai-compatible",
		BaseURL:  "https://example.invalid/v1",
		APIKey:   "secret",
		Model:    "demo-model",
	}

	if err := llm.SaveConfigFile(path, original); err != nil {
		t.Fatalf("save config: %v", err)
	}

	loaded, err := llm.LoadConfigFile(path)
	if err != nil {
		t.Fatalf("load config: %v", err)
	}
	if loaded.Provider != original.Provider || loaded.BaseURL != original.BaseURL || loaded.APIKey != original.APIKey || loaded.Model != original.Model {
		t.Fatalf("unexpected loaded config: %#v", loaded)
	}

	resolved, err := llm.ResolveConfig(path, "", "", "", "override-model")
	if err != nil {
		t.Fatalf("resolve config: %v", err)
	}
	if resolved.Provider != original.Provider {
		t.Fatalf("expected provider from file, got %q", resolved.Provider)
	}
	if resolved.Model != "override-model" {
		t.Fatalf("expected model override, got %q", resolved.Model)
	}
	if resolved.APIKey != original.APIKey {
		t.Fatalf("expected api key from file, got %q", resolved.APIKey)
	}
}
