package main

import (
	"flag"
	"log"
	"os"
	"os/signal"
	"syscall"

	"lab6-project/internal/engine"
	"lab6-project/internal/server"
	"lab6-project/internal/workflow"
)

func main() {
	httpAddr := flag.String("http", ":19300", "http listen address")
	workflowPath := flag.String("workflow", "configs/exp6-demo.yaml", "default workflow path")
	registryAddr := flag.String("registry", "127.0.0.1:9200", "lab5 registry address")
	flag.Parse()

	definition, err := workflow.LoadFromFile(*workflowPath)
	if err != nil {
		log.Fatalf("load workflow: %v", err)
	}

	eng := engine.New(engine.Config{
		RegistryAddr: *registryAddr,
	})
	api := server.New(*httpAddr, eng, definition)
	if err := api.Start(); err != nil {
		log.Fatalf("start workflow server: %v", err)
	}
	defer api.Close()

	log.Printf("workflow server listening on %s", api.Addr())

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh
}
