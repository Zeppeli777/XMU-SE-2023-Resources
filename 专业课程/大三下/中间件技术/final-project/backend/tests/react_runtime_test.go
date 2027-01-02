package tests

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/workflow"
)

func TestReActAgentChainCompletes(t *testing.T) {
	t.Parallel()

	workspaceDir := t.TempDir()
	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "react-demo",
		Nodes: []workflow.Node{
			{
				ID:     "ingest",
				Type:   workflow.NodeTask,
				Action: "react_ingest",
				Value:  "source: local-assignment; requirement: finish middleware experiments and generate a report.",
			},
			{ID: "plan", Type: workflow.NodeTask, Action: "react_plan"},
			{ID: "report", Type: workflow.NodeTask, Action: "react_report"},
			{ID: "review", Type: workflow.NodeTask, Action: "react_review"},
			{ID: "archive", Type: workflow.NodeTask, Action: "react_archive"},
		},
	}

	instance := eng.SubmitWithContext(def, map[string]any{
		"workspacePath": workspaceDir,
		"workspaceName": filepath.Base(workspaceDir),
	})
	waitForState(t, eng, instance.ID, engine.StateCompleted)

	got := eng.Get(instance.ID)
	requirement, _ := got.Context["assignmentRequirement"].(string)
	if !strings.Contains(requirement, "middleware experiments") {
		t.Fatalf("expected ingested requirement, got %q", requirement)
	}
	sourceType, _ := got.Context["assignmentSourceType"].(string)
	if sourceType != "local" {
		t.Fatalf("expected local source type, got %q", sourceType)
	}
	sourceLocation, _ := got.Context["assignmentSourceLocation"].(string)
	if sourceLocation != "local-assignment" {
		t.Fatalf("expected source location, got %q", sourceLocation)
	}

	plan, _ := got.Context["plan"].([]string)
	if len(plan) < 3 {
		t.Fatalf("expected generated plan, got %#v", got.Context["plan"])
	}

	report, _ := got.Context["reportDraft"].(string)
	if !strings.Contains(report, "## Assignment Overview") && !strings.Contains(report, "## 作业概述") {
		t.Fatalf("expected report draft to contain report sections, got %q", report)
	}

	reportMarkdownPath, _ := got.Context["reportMarkdownPath"].(string)
	reportDocxPath, _ := got.Context["reportDocxPath"].(string)
	reportWorkspacePath, _ := got.Context["reportWorkspacePath"].(string)
	assignmentSnapshotPath, _ := got.Context["assignmentSnapshotPath"].(string)
	planPath, _ := got.Context["planPath"].(string)
	reviewPath, _ := got.Context["reviewPath"].(string)
	archivePath, _ := got.Context["archivePath"].(string)
	if reportMarkdownPath == "" || reportDocxPath == "" {
		t.Fatalf("expected report artifacts, got md=%q docx=%q", reportMarkdownPath, reportDocxPath)
	}
	if reportWorkspacePath != workspaceDir {
		t.Fatalf("expected report workspace path %q, got %q", workspaceDir, reportWorkspacePath)
	}
	if !strings.Contains(reportMarkdownPath, workspaceDir) || !strings.Contains(reportDocxPath, workspaceDir) {
		t.Fatalf("expected artifacts under workspace dir, got md=%q docx=%q", reportMarkdownPath, reportDocxPath)
	}
	for label, path := range map[string]string{
		"assignment": assignmentSnapshotPath,
		"plan":       planPath,
		"review":     reviewPath,
		"archive":    archivePath,
	} {
		if path == "" {
			t.Fatalf("expected %s artifact path, got empty", label)
		}
		if !strings.Contains(path, workspaceDir) {
			t.Fatalf("expected %s artifact under workspace dir, got %q", label, path)
		}
		if _, err := os.Stat(path); err != nil {
			t.Fatalf("expected %s artifact to exist at %q: %v", label, path, err)
		}
	}

	reviewStatus, _ := got.Context["reviewStatus"].(string)
	if reviewStatus != "approved" && reviewStatus != "needs_revision" {
		t.Fatalf("expected a quality review status, got %q", reviewStatus)
	}

	if _, ok := got.Context["archiveRecord"].(string); !ok {
		t.Fatalf("expected archive record in context, got %#v", got.Context["archiveRecord"])
	}

	memoryProfile, _ := got.Context["memoryProfile"].(map[string]any)
	if memoryProfile["style"] != "workspace-derived-coursework" {
		t.Fatalf("expected style memory profile, got %#v", memoryProfile)
	}

	transcript, _ := got.Context["reactTranscript"].([]string)
	if len(transcript) < 5 {
		t.Fatalf("expected react transcript entries, got %#v", got.Context["reactTranscript"])
	}
}

func TestReActIngestParsesRemoteSource(t *testing.T) {
	t.Parallel()

	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "react-ingest-remote",
		Nodes: []workflow.Node{
			{
				ID:     "ingest",
				Type:   workflow.NodeTask,
				Action: "react_ingest",
				Value:  "source: website=https://course.example.com/exp6; requirement: collect the assignment details.",
			},
		},
	}

	instance := eng.SubmitWithContext(def, map[string]any{"workspacePath": t.TempDir()})
	waitForState(t, eng, instance.ID, engine.StateCompleted)

	got := eng.Get(instance.ID)
	if got.Context["assignmentSourceType"] != "web" {
		t.Fatalf("expected web source type, got %#v", got.Context["assignmentSourceType"])
	}
	if got.Context["assignmentSourceLocation"] != "https://course.example.com/exp6" {
		t.Fatalf("expected parsed source location, got %#v", got.Context["assignmentSourceLocation"])
	}
}

func TestReActIngestReadsAssignmentFile(t *testing.T) {
	t.Parallel()

	dir := t.TempDir()
	path := filepath.Join(dir, "assignment.txt")
	content := "Implement a multi-agent ReAct workflow and export the course report."
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		t.Fatalf("write assignment file: %v", err)
	}

	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "react-ingest-file",
		Nodes: []workflow.Node{
			{
				ID:     "ingest",
				Type:   workflow.NodeTask,
				Action: "react_ingest",
				Value:  "source: file=" + path,
			},
		},
	}

	instance := eng.SubmitWithContext(def, map[string]any{"workspacePath": t.TempDir()})
	waitForState(t, eng, instance.ID, engine.StateCompleted)

	got := eng.Get(instance.ID)
	if got.Context["assignmentSourceType"] != "file" {
		t.Fatalf("expected file source type, got %#v", got.Context["assignmentSourceType"])
	}
	if got.Context["assignmentRequirement"] != content {
		t.Fatalf("expected file content requirement, got %#v", got.Context["assignmentRequirement"])
	}
}

func TestReActReviewFailsWithoutReport(t *testing.T) {
	t.Parallel()

	eng := engine.New(engine.Config{})
	def := workflow.Definition{
		Name: "react-review-fail",
		Nodes: []workflow.Node{
			{ID: "review", Type: workflow.NodeTask, Action: "react_review"},
		},
	}

	instance := eng.Submit(def)
	waitForState(t, eng, instance.ID, engine.StateFailed)

	got := eng.Get(instance.ID)
	if got.Nodes[0].Error == "" {
		t.Fatalf("expected review node error, got %#v", got.Nodes[0])
	}
}
