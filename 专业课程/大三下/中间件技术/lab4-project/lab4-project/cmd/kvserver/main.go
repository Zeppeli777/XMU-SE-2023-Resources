package main

import (
	"flag"
	"log"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"
	"time"

	"lab4-project/internal/server"
	"lab4-project/internal/store"
)

func main() {
	tcpAddr := flag.String("tcp", ":9100", "tcp listen address")
	httpAddr := flag.String("http", ":19100", "http listen address")
	snapshotPath := flag.String("snapshot", filepath.Join("data", "kv.snapshot.json"), "snapshot file path")
	cleanupInterval := flag.Duration("cleanup", 2*time.Second, "expired key cleanup interval")
	flag.Parse()

	if err := os.MkdirAll(filepath.Dir(*snapshotPath), 0o755); err != nil {
		log.Fatalf("create snapshot dir failed: %v", err)
	}

	kvStore, err := store.NewStore(*snapshotPath, *cleanupInterval)
	if err != nil {
		log.Fatalf("create store failed: %v", err)
	}
	defer kvStore.Close()

	svc := server.New(server.Config{
		TCPAddr:       *tcpAddr,
		HTTPAddr:      *httpAddr,
		CleanupTicker: *cleanupInterval,
	}, kvStore)

	if err := svc.Start(); err != nil {
		log.Fatalf("start server failed: %v", err)
	}
	defer svc.Close()

	log.Printf("kv server listening on tcp=%s http=%s", svc.TCPAddr(), svc.HTTPAddr())

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh
	log.Println("shutting down kv server")
}
