package main

import (
	"flag"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	"lab5-project/internal/registry"
	"lab5-project/internal/server"
)

func main() {
	tcpAddr := flag.String("tcp", ":9200", "tcp listen address")
	httpAddr := flag.String("http", ":19200", "http listen address")
	lease := flag.Duration("lease", 8*time.Second, "instance lease duration")
	sweep := flag.Duration("sweep", 2*time.Second, "lease sweep interval")
	flag.Parse()

	reg := registry.New(*lease, *sweep)
	defer reg.Close()

	svc := server.New(server.Config{
		TCPAddr:  *tcpAddr,
		HTTPAddr: *httpAddr,
	}, reg)
	if err := svc.Start(); err != nil {
		log.Fatalf("start registry: %v", err)
	}
	defer svc.Close()

	log.Printf("registry listening on tcp=%s http=%s", svc.TCPAddr(), svc.HTTPAddr())

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh
	log.Println("shutting down registry")
}
