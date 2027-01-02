package tests

import (
	"bufio"
	"encoding/json"
	"net"
	"net/http"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"lab4-project/internal/server"
	"lab4-project/internal/store"
)

func TestKVServerEndToEnd(t *testing.T) {
	t.Parallel()

	snapshotPath := filepath.Join(t.TempDir(), "kv.json")
	kvStore, err := store.NewStore(snapshotPath, 20*time.Millisecond)
	if err != nil {
		t.Fatalf("create store: %v", err)
	}
	defer kvStore.Close()

	svc := server.New(server.Config{
		TCPAddr:  "127.0.0.1:0",
		HTTPAddr: "127.0.0.1:0",
	}, kvStore)
	if err := svc.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	defer svc.Close()

	assertResponse(t, svc.TCPAddr(), "PING", "+OK")
	assertResponse(t, svc.TCPAddr(), "SET user alice 50", "+OK")
	assertResponse(t, svc.TCPAddr(), "GET user", "$alice")

	time.Sleep(70 * time.Millisecond)
	assertResponse(t, svc.TCPAddr(), "GET user", "$nil")
	assertResponse(t, svc.TCPAddr(), "SET session token", "+OK")
	assertResponse(t, svc.TCPAddr(), "SAVE", "+OK")

	resp, err := http.Get("http://" + svc.HTTPAddr() + "/api/status")
	if err != nil {
		t.Fatalf("status api: %v", err)
	}
	defer resp.Body.Close()

	var payload map[string]any
	if err := json.NewDecoder(resp.Body).Decode(&payload); err != nil {
		t.Fatalf("decode status api: %v", err)
	}
	keys, ok := payload["keys"].([]any)
	if !ok || len(keys) == 0 {
		t.Fatalf("expected non-empty keys payload, got %#v", payload["keys"])
	}
}

func TestSnapshotReload(t *testing.T) {
	t.Parallel()

	snapshotPath := filepath.Join(t.TempDir(), "kv.json")
	first, err := store.NewStore(snapshotPath, 20*time.Millisecond)
	if err != nil {
		t.Fatalf("create first store: %v", err)
	}
	first.Set("persisted", "value", 0)
	if err := first.Save(); err != nil {
		t.Fatalf("save snapshot: %v", err)
	}
	_ = first.Close()

	second, err := store.NewStore(snapshotPath, 20*time.Millisecond)
	if err != nil {
		t.Fatalf("create second store: %v", err)
	}
	defer second.Close()

	value, ok := second.Get("persisted")
	if !ok || value != "value" {
		t.Fatalf("expected persisted value, got ok=%v value=%q", ok, value)
	}
}

func assertResponse(t *testing.T, addr, command, want string) {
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
	if got := strings.TrimSpace(response); got != want {
		t.Fatalf("command %q => %q, want %q", command, got, want)
	}
}
