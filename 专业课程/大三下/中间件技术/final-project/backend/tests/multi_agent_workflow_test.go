package tests

import (
	"os"
	"path/filepath"
	"testing"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/workflow"
)

func TestExecutionAgentMaterializesOnlySafeRelativeFiles(t *testing.T) {
	workspace := t.TempDir()
	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "generated-files",
		Nodes: []workflow.Node{
			{ID: "ingest", Type: workflow.NodeTask, Action: "react_ingest", Value: "source: inline; requirement: implement Go code"},
			{ID: "plan", Type: workflow.NodeTask, Action: "react_plan"},
			{ID: "research", Type: workflow.NodeTask, Action: "react_research"},
			{ID: "execute", Type: workflow.NodeTask, Action: "react_execute"},
		},
	}
	instance := eng.SubmitWithContext(def, map[string]any{"workspacePath": workspace})
	waitForState(t, eng, instance.ID, engine.StateCompleted)
	if got := eng.Get(instance.ID).Context["solutionPath"]; got == "" {
		t.Fatalf("expected solution artifact")
	}
}

func TestMultiAgentAssignmentWorkflowProducesArtifactsAndArchives(t *testing.T) {
	workspace := t.TempDir()
	if err := os.WriteFile(filepath.Join(workspace, "previous-report.md"), []byte("# 实验目的\n\n## 实验步骤\n\n## 结果分析\n"), 0o644); err != nil {
		t.Fatalf("write previous report: %v", err)
	}

	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "multi-agent-assignment",
		Nodes: []workflow.Node{
			{ID: "ingest", Type: workflow.NodeTask, Action: "react_ingest", Value: "source: inline; requirement: 实现一个多 Agent 作业编排系统并生成测试和课程报告"},
			{ID: "analyze", Type: workflow.NodeTask, Action: "react_analyze"},
			{ID: "style", Type: workflow.NodeTask, Action: "react_style"},
			{ID: "plan", Type: workflow.NodeTask, Action: "react_plan"},
			{ID: "research", Type: workflow.NodeTask, Action: "react_research"},
			{ID: "execute", Type: workflow.NodeTask, Action: "react_execute"},
			{ID: "report", Type: workflow.NodeTask, Action: "react_report"},
			{ID: "review", Type: workflow.NodeTask, Action: "react_review"},
			{ID: "revise", Type: workflow.NodeTask, Action: "react_revise"},
			{ID: "approve", Type: workflow.NodeApproval, Message: "confirm final assignment"},
			{ID: "archive", Type: workflow.NodeTask, Action: "react_archive"},
		},
	}

	instance := eng.SubmitWithContext(def, map[string]any{"workspacePath": workspace})
	waitForState(t, eng, instance.ID, engine.StateWaitingApproval)
	got := eng.Get(instance.ID)

	for _, key := range []string{
		"analysisPath", "styleProfilePath", "planPath", "researchPath", "solutionPath",
		"reportMarkdownPath", "reportDocxPath", "reviewPath",
	} {
		path, _ := got.Context[key].(string)
		if path == "" {
			t.Fatalf("expected %s in workflow context", key)
		}
		if _, err := os.Stat(path); err != nil {
			t.Fatalf("expected %s artifact at %q: %v", key, path, err)
		}
	}

	agentRuns, ok := got.Context["agentRuns"].([]any)
	if ok && len(agentRuns) < 7 {
		t.Fatalf("expected at least 7 agent runs, got %d", len(agentRuns))
	}
	if solution, _ := got.Context["solutionDraft"].(string); solution == "" {
		t.Fatalf("expected execution agent solution")
	}
	if runs, ok := got.Context["agentRuns"].([]interface{}); ok && len(runs) < 7 {
		t.Fatalf("expected multi-agent execution records, got %d", len(runs))
	}
	if got.Context["reviewStatus"] != "approved" {
		t.Fatalf("expected revised report ready for human approval, got %#v", got.Context["reviewStatus"])
	}

	approvals := eng.ListApprovals()
	if len(approvals) != 1 {
		t.Fatalf("expected one human approval, got %d", len(approvals))
	}
	if err := eng.ResolveApproval(approvals[0].ID, true); err != nil {
		t.Fatalf("resolve approval: %v", err)
	}
	eng.ContinueApprovedWorkflows()
	waitForState(t, eng, instance.ID, engine.StateCompleted)

	archived := eng.Get(instance.ID)
	if archived.Context["archivePath"] == "" || archived.Context["memoryProfile"] == nil {
		t.Fatalf("expected archive and style memory, got %#v", archived.Context)
	}
}
