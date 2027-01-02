package tests

import (
	"bufio"
	"encoding/json"
	"net"
	"strings"
	"testing"
	"time"

	"lab5-project/internal/registry"
	"lab5-project/internal/server"
)

func TestRegistryLifecycle(t *testing.T) {
	t.Parallel()

	reg := registry.New(120*time.Millisecond, 20*time.Millisecond)
	defer reg.Close()

	svc := server.New(server.Config{
		TCPAddr:  "127.0.0.1:0",
		HTTPAddr: "127.0.0.1:0",
	}, reg)
	if err := svc.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	defer svc.Close()

	resp := sendCommand(t, svc.TCPAddr(), `REGISTER kv-store 127.0.0.1 9100 {"role":"primary"}`)
	if !strings.HasPrefix(resp, "+OK ") {
		t.Fatalf("unexpected register response: %s", resp)
	}
	instanceID := strings.TrimPrefix(resp, "+OK ")

	resp = sendCommand(t, svc.TCPAddr(), "DISCOVER kv-store")
	if !strings.HasPrefix(resp, "$") {
		t.Fatalf("unexpected discover response: %s", resp)
	}

	var instances []map[string]any
	if err := json.Unmarshal([]byte(strings.TrimPrefix(resp, "$")), &instances); err != nil {
		t.Fatalf("decode discover payload: %v", err)
	}
	if len(instances) != 1 {
		t.Fatalf("expected 1 instance, got %d", len(instances))
	}

	if got := sendCommand(t, svc.TCPAddr(), "HEARTBEAT "+instanceID); got != "+OK" {
		t.Fatalf("unexpected heartbeat response: %s", got)
	}
	if got := sendCommand(t, svc.TCPAddr(), "DEREGISTER "+instanceID); got != ":1" {
		t.Fatalf("unexpected deregister response: %s", got)
	}
	if got := sendCommand(t, svc.TCPAddr(), "DISCOVER kv-store"); got != "$nil" {
		t.Fatalf("expected empty discovery, got %s", got)
	}
}

func TestRegistryLeaseExpiry(t *testing.T) {
	t.Parallel()

	reg := registry.New(80*time.Millisecond, 20*time.Millisecond)
	defer reg.Close()

	svc := server.New(server.Config{
		TCPAddr:  "127.0.0.1:0",
		HTTPAddr: "127.0.0.1:0",
	}, reg)
	if err := svc.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	defer svc.Close()

	resp := sendCommand(t, svc.TCPAddr(), `REGISTER worker 127.0.0.1 9300 {"kind":"job"}`)
	if !strings.HasPrefix(resp, "+OK ") {
		t.Fatalf("unexpected register response: %s", resp)
	}

	time.Sleep(160 * time.Millisecond)
	if got := sendCommand(t, svc.TCPAddr(), "DISCOVER worker"); got != "$nil" {
		t.Fatalf("expected expired instance to be gone, got %s", got)
	}
}

func sendCommand(t *testing.T, addr, command string) string {
	t.Helper()

	conn, err := net.DialTimeout("tcp", addr, 2*time.Second)
	if err != nil {
		t.Fatalf("dial %s: %v", addr, err)
	}
	defer conn.Close()

	if _, err := conn.Write([]byte(command + "\n")); err != nil {
		t.Fatalf("write command: %v", err)
	}
	response, err := bufio.NewReader(conn).ReadString('\n')
	if err != nil {
		t.Fatalf("read response: %v", err)
	}
	return strings.TrimSpace(response)
}
