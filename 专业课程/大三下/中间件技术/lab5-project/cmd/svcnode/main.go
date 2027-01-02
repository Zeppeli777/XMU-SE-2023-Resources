package main

import (
	"bufio"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"
)

func main() {
	registryAddr := flag.String("registry", "127.0.0.1:9200", "registry address")
	service := flag.String("service", "kv-store", "service name")
	host := flag.String("host", "127.0.0.1", "instance host")
	port := flag.Int("port", 9100, "instance port")
	meta := flag.String("meta", `{"role":"primary"}`, "metadata json")
	interval := flag.Duration("heartbeat", 2*time.Second, "heartbeat interval")
	flag.Parse()

	instanceID, err := register(*registryAddr, *service, *host, *port, *meta)
	if err != nil {
		log.Fatalf("register failed: %v", err)
	}
	log.Printf("registered instance %s", instanceID)

	stopCh := make(chan struct{})
	go heartbeatLoop(*registryAddr, instanceID, *interval, stopCh)

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)
	<-sigCh
	close(stopCh)

	if _, err := sendCommand(*registryAddr, "DEREGISTER "+instanceID); err != nil {
		log.Printf("deregister failed: %v", err)
	}
}

func register(addr, service, host string, port int, meta string) (string, error) {
	response, err := sendCommand(addr, fmt.Sprintf("REGISTER %s %s %d %s", service, host, port, meta))
	if err != nil {
		return "", err
	}
	if !strings.HasPrefix(response, "+OK ") {
		return "", fmt.Errorf("unexpected response: %s", response)
	}
	return strings.TrimPrefix(response, "+OK "), nil
}

func heartbeatLoop(addr, instanceID string, interval time.Duration, stopCh <-chan struct{}) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()

	for {
		select {
		case <-ticker.C:
			if _, err := sendCommand(addr, "HEARTBEAT "+instanceID); err != nil {
				log.Printf("heartbeat failed: %v", err)
			}
		case <-stopCh:
			return
		}
	}
}

func sendCommand(addr, command string) (string, error) {
	conn, err := net.DialTimeout("tcp", addr, 2*time.Second)
	if err != nil {
		return "", err
	}
	defer conn.Close()

	if _, err := fmt.Fprintf(conn, "%s\n", command); err != nil {
		return "", err
	}

	response, err := bufio.NewReader(conn).ReadString('\n')
	if err != nil {
		return "", err
	}
	return strings.TrimSpace(response), nil
}
