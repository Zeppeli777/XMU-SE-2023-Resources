package tests

import (
	"bytes"
	"encoding/json"
	"net/http"
	"os"
	"path/filepath"
	"testing"
	"time"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/runtimefs"
	"final-project/backend/internal/server"
	"final-project/backend/internal/workflow"
)

func TestPostWorkflowAcceptsCustomAssignmentRequest(t *testing.T) {
	root := t.TempDir()
	workspacePath := filepath.Join(root, "labx-project")
	runtimeDir := filepath.Join(root, "runtime")
	if err := os.MkdirAll(workspacePath, 0o755); err != nil {
		t.Fatalf("create workspace dir: %v", err)
	}
	prev := os.Getenv("FINAL_PROJECT_RUNTIME_DIR")
	if err := os.Setenv("FINAL_PROJECT_RUNTIME_DIR", runtimeDir); err != nil {
		t.Fatalf("set env: %v", err)
	}
	t.Cleanup(func() {
		_ = os.Setenv("FINAL_PROJECT_RUNTIME_DIR", prev)
	})

	defaultDef := workflow.Definition{
		Name: "default",
		Nodes: []workflow.Node{
			{ID: "ingest", Type: workflow.NodeTask, Action: "react_ingest", Value: "source: local-doc; requirement: default task"},
		},
	}
	api := server.New("127.0.0.1:0", engine.New(engine.Config{}), defaultDef)
	if err := api.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	t.Cleanup(func() { _ = api.Close() })

	assignmentPath := filepath.Join(t.TempDir(), "lab4-6.txt")
	content := "Complete the code, tests, and report for lab4 to lab6."
	if err := os.WriteFile(assignmentPath, []byte(content), 0o644); err != nil {
		t.Fatalf("write assignment file: %v", err)
	}

	payload, err := json.Marshal(map[string]any{
		"name":          "middleware-labs",
		"courseType":    "middleware",
		"source":        assignmentPath,
		"skills":        []string{"doc-report", "code-generation", "paper-search"},
		"workspacePath": workspacePath,
	})
	if err != nil {
		t.Fatalf("marshal request: %v", err)
	}

	resp, err := http.Post("http://"+api.Addr()+"/api/workflows", "application/json", bytes.NewBuffer(payload))
	if err != nil {
		t.Fatalf("post workflow: %v", err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("expected status 200, got %d", resp.StatusCode)
	}

	var created engine.WorkflowInstance
	if err := json.NewDecoder(resp.Body).Decode(&created); err != nil {
		t.Fatalf("decode response: %v", err)
	}

	waitForState(t, api.Engine(), created.ID, engine.StateWaitingApproval)
	approvals := api.Engine().ListApprovals()
	if len(approvals) != 1 {
		t.Fatalf("expected one approval, got %d", len(approvals))
	}
	if err := api.Engine().ResolveApproval(approvals[0].ID, true); err != nil {
		t.Fatalf("resolve approval: %v", err)
	}
	api.Engine().ContinueApprovedWorkflows()
	waitForState(t, api.Engine(), created.ID, engine.StateCompleted)

	got := api.Engine().Get(created.ID)
	if got.Name != "middleware-labs" {
		t.Fatalf("expected custom workflow name, got %q", got.Name)
	}
	if got.Context["courseType"] != "middleware" {
		t.Fatalf("expected course type in context, got %#v", got.Context["courseType"])
	}
	skills, _ := got.Context["skillProfile"].([]string)
	if len(skills) != 3 {
		t.Fatalf("expected skill profile, got %#v", got.Context["skillProfile"])
	}
	requirement, _ := got.Context["assignmentRequirement"].(string)
	if requirement != content {
		t.Fatalf("expected custom requirement, got %q", requirement)
	}
	if got.Context["workspacePath"] != workspacePath {
		t.Fatalf("expected workspace path in context, got %#v", got.Context["workspacePath"])
	}
}

func TestWorkspacesEndpointAndWorkspaceValidation(t *testing.T) {
	root := t.TempDir()
	for _, name := range []string{"final-project", "lab4-project"} {
		if err := os.MkdirAll(filepath.Join(root, name), 0o755); err != nil {
			t.Fatalf("create workspace dir: %v", err)
		}
	}

	prev := os.Getenv("FINAL_PROJECT_RUNTIME_DIR")
	if err := os.Setenv("FINAL_PROJECT_RUNTIME_DIR", filepath.Join(root, "runtime")); err != nil {
		t.Fatalf("set env: %v", err)
	}
	t.Cleanup(func() {
		_ = os.Setenv("FINAL_PROJECT_RUNTIME_DIR", prev)
	})

	defaultDef := workflow.Definition{Name: "default"}
	api := server.New("127.0.0.1:0", engine.New(engine.Config{}), defaultDef)
	if err := api.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	t.Cleanup(func() { _ = api.Close() })

	resp, err := http.Get("http://" + api.Addr() + "/api/workspaces")
	if err != nil {
		t.Fatalf("get workspaces: %v", err)
	}
	defer resp.Body.Close()

	var workspaces []runtimefs.Workspace
	if err := json.NewDecoder(resp.Body).Decode(&workspaces); err != nil {
		t.Fatalf("decode workspaces: %v", err)
	}
	if len(workspaces) != 2 {
		t.Fatalf("expected 2 workspaces, got %d", len(workspaces))
	}

	invalidPayload, err := json.Marshal(map[string]any{
		"name":          "invalid-workspace",
		"workspacePath": filepath.Join(t.TempDir(), "outside"),
	})
	if err != nil {
		t.Fatalf("marshal invalid payload: %v", err)
	}
	invalidResp, err := http.Post("http://"+api.Addr()+"/api/workflows", "application/json", bytes.NewBuffer(invalidPayload))
	if err != nil {
		t.Fatalf("post invalid workflow: %v", err)
	}
	defer invalidResp.Body.Close()
	if invalidResp.StatusCode != http.StatusBadRequest {
		t.Fatalf("expected 400 for invalid workspace, got %d", invalidResp.StatusCode)
	}
}

func TestRuntimeConfigEndpointPersistsAndUpdatesEngine(t *testing.T) {
	root := t.TempDir()
	configPath := filepath.Join(root, "llm.local.json")

	defaultDef := workflow.Definition{Name: "default"}
	eng := engine.New(engine.Config{})
	api := server.New("127.0.0.1:0", eng, defaultDef)
	api.SetLLMConfigPath(configPath)
	if err := api.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	t.Cleanup(func() { _ = api.Close() })

	payload, err := json.Marshal(map[string]any{
		"provider": "moonshot",
		"baseUrl":  "https://api.moonshot.cn/v1",
		"apiKey":   "secret-1",
		"model":    "moonshot-v1-8k",
	})
	if err != nil {
		t.Fatalf("marshal payload: %v", err)
	}

	resp, err := http.Post("http://"+api.Addr()+"/api/runtime/config", "application/json", bytes.NewBuffer(payload))
	if err != nil {
		t.Fatalf("post runtime config: %v", err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("expected status 200, got %d", resp.StatusCode)
	}

	runtimeResp, err := http.Get("http://" + api.Addr() + "/api/runtime")
	if err != nil {
		t.Fatalf("get runtime: %v", err)
	}
	defer runtimeResp.Body.Close()

	var runtime struct {
		LLM struct {
			Provider         string `json:"provider"`
			Model            string `json:"model"`
			APIKeyConfigured bool   `json:"apiKeyConfigured"`
			ConfigPath       string `json:"configPath"`
		} `json:"llm"`
	}
	if err := json.NewDecoder(runtimeResp.Body).Decode(&runtime); err != nil {
		t.Fatalf("decode runtime: %v", err)
	}
	if runtime.LLM.Provider != "moonshot" || runtime.LLM.Model != "moonshot-v1-8k" {
		t.Fatalf("unexpected runtime llm: %#v", runtime.LLM)
	}
	if !runtime.LLM.APIKeyConfigured {
		t.Fatalf("expected api key configured in runtime status")
	}
	if runtime.LLM.ConfigPath != configPath {
		t.Fatalf("expected config path %q, got %q", configPath, runtime.LLM.ConfigPath)
	}

	fileConfig, err := os.ReadFile(configPath)
	if err != nil {
		t.Fatalf("read saved config: %v", err)
	}
	if !bytes.Contains(fileConfig, []byte(`"apiKey": "secret-1"`)) {
		t.Fatalf("expected api key written to config file, got %s", string(fileConfig))
	}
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
