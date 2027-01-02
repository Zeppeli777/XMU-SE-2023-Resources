package main

import (
	"flag"
	"log"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/llm"
	"final-project/backend/internal/server"
	"final-project/backend/internal/workflow"
)

func main() {
	httpAddr := flag.String("http", ":19300", "http listen address")
	workflowPath := flag.String("workflow", "configs/exp6-demo.yaml", "default workflow path")
	registryAddr := flag.String("registry", "127.0.0.1:9200", "lab5 registry address")
	kvEnabled := flag.Bool("kv", false, "enable optional lab4/lab5 kv integration")
	llmConfigPath := flag.String("llm-config", "", "llm config json file path")
	llmProvider := flag.String("llm-provider", "", "llm provider: mock, moonshot, minimax, or openai-compatible")
	llmBaseURL := flag.String("llm-base-url", "", "llm api base url")
	llmAPIKey := flag.String("llm-api-key", "", "llm api key; prefer LLM_API_KEY env var")
	llmModel := flag.String("llm-model", "", "llm model name")
	flag.Parse()

	configPath := resolveLLMConfigPath(*llmConfigPath)

	definition, err := workflow.LoadFromFile(*workflowPath)
	if err != nil {
		log.Fatalf("load workflow: %v", err)
	}

	llmCfg, err := llm.ResolveConfig(configPath, *llmProvider, *llmBaseURL, *llmAPIKey, *llmModel)
	if err != nil {
		log.Fatalf("load llm config: %v", err)
	}

	eng := engine.New(engine.Config{
		RegistryAddr: *registryAddr,
		KVEnabled:    *kvEnabled,
		LLM:          llmCfg,
	})
	api := server.New(*httpAddr, eng, definition)
	api.SetLLMConfigPath(configPath)
	if err := api.Start(); err != nil {
		log.Fatalf("start workflow server: %v", err)
	}
	defer api.Close()

	log.Printf("workflow server listening on %s", api.Addr())
	if configPath != "" {
		log.Printf("llm config file: %s", configPath)
	}

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh
}

func resolveLLMConfigPath(flagValue string) string {
	if value := filepath.Clean(flagValue); flagValue != "" {
		return value
	}
	if value := os.Getenv("LLM_CONFIG_FILE"); value != "" {
		return filepath.Clean(value)
	}
	return filepath.Join("configs", "llm.local.json")
}
