package tests

import (
	"net"
	"strings"
	"testing"
	"time"

	"lab6-project/internal/engine"
	"lab6-project/internal/workflow"
)

func TestWorkflowFailsWithoutRegistryService(t *testing.T) {
	t.Parallel()

	eng := engine.New(engine.Config{RegistryAddr: "127.0.0.1:65530"})
	def := workflow.Definition{
		Name: "demo",
		Nodes: []workflow.Node{
			{ID: "discover", Type: workflow.NodeTask, Action: "discover_kv"},
		},
	}

	instance := eng.Submit(def)
	waitForState(t, eng, instance.ID, engine.StateFailed)
}

func TestApprovalLifecycle(t *testing.T) {
	t.Parallel()

	registryServer, kvServer := startFakeInfra(t)
	eng := engine.New(engine.Config{RegistryAddr: registryServer})
	def := workflow.Definition{
		Name: "demo",
		Nodes: []workflow.Node{
			{ID: "discover", Type: workflow.NodeTask, Action: "discover_kv"},
			{ID: "set", Type: workflow.NodeTask, Action: "kv_set", Key: "workflow-demo", Value: "ready"},
			{ID: "get", Type: workflow.NodeTask, Action: "kv_get", Key: "workflow-demo", Expect: "ready"},
			{ID: "approve", Type: workflow.NodeApproval, Message: "approve?"},
		},
	}
	_ = kvServer

	instance := eng.Submit(def)
	waitForState(t, eng, instance.ID, engine.StateWaitingApproval)

	approvals := eng.ListApprovals()
	if len(approvals) != 1 {
		t.Fatalf("expected one approval, got %d", len(approvals))
	}
	if err := eng.ResolveApproval(approvals[0].ID, true); err != nil {
		t.Fatalf("resolve approval: %v", err)
	}
	eng.ContinueApprovedWorkflows(def)
	waitForState(t, eng, instance.ID, engine.StateCompleted)
}

func startFakeInfra(t *testing.T) (string, string) {
	t.Helper()

	kvListener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatalf("listen kv: %v", err)
	}
	go func() {
		for {
			conn, err := kvListener.Accept()
			if err != nil {
				return
			}
			go func(c net.Conn) {
				defer c.Close()
				buf := make([]byte, 128)
				n, _ := c.Read(buf)
				command := strings.TrimSpace(string(buf[:n]))
				switch {
				case strings.HasPrefix(command, "SET "):
					_, _ = c.Write([]byte("+OK\n"))
				case strings.HasPrefix(command, "GET "):
					_, _ = c.Write([]byte("$ready\n"))
				default:
					_, _ = c.Write([]byte("-ERR unsupported\n"))
				}
			}(conn)
		}
	}()

	registryPayload := `[{"id":"kv-1","service":"kv-store","host":"127.0.0.1","port":` + strings.Split(kvListener.Addr().String(), ":")[1] + `}]`
	registryListener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatalf("listen registry: %v", err)
	}
	go func() {
		for {
			conn, err := registryListener.Accept()
			if err != nil {
				return
			}
			go func(c net.Conn) {
				defer c.Close()
				buf := make([]byte, 128)
				n, _ := c.Read(buf)
				command := strings.TrimSpace(string(buf[:n]))
				if strings.HasPrefix(command, "DISCOVER kv-store") {
					_, _ = c.Write([]byte("$" + registryPayload + "\n"))
					return
				}
				_, _ = c.Write([]byte("$nil\n"))
			}(conn)
		}
	}()

	return registryListener.Addr().String(), kvListener.Addr().String()
}

func waitForState(t *testing.T, eng *engine.Engine, workflowID string, want engine.WorkflowState) {
	t.Helper()

	deadline := time.Now().Add(2 * time.Second)
	for time.Now().Before(deadline) {
		instance := eng.Get(workflowID)
		if instance.State == want {
			return
		}
		time.Sleep(20 * time.Millisecond)
	}
	t.Fatalf("workflow %s did not reach state %s in time", workflowID, want)
}
