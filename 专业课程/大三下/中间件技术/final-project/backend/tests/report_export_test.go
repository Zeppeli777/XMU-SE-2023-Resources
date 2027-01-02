package tests

import (
	"archive/zip"
	"encoding/json"
	"net/http"
	"os"
	"testing"

	"final-project/backend/internal/engine"
	"final-project/backend/internal/server"
	"final-project/backend/internal/workflow"
)

func TestReportEndpointsExposeDraftAndDownload(t *testing.T) {
	t.Parallel()
	workspaceDir := t.TempDir()

	def := workflow.Definition{
		Name: "report-demo",
		Nodes: []workflow.Node{
			{ID: "ingest", Type: workflow.NodeTask, Action: "react_ingest", Value: "来源: 本地输入; 要求: 生成实验报告"},
			{ID: "plan", Type: workflow.NodeTask, Action: "react_plan"},
			{ID: "report", Type: workflow.NodeTask, Action: "react_report"},
		},
	}
	api := server.New("127.0.0.1:0", engine.New(engine.Config{}), def)
	if err := api.Start(); err != nil {
		t.Fatalf("start server: %v", err)
	}
	t.Cleanup(func() { _ = api.Close() })

	instance := api.Engine().SubmitWithContext(def, map[string]any{"workspacePath": workspaceDir})
	waitForState(t, api.Engine(), instance.ID, engine.StateCompleted)

	resp, err := http.Get("http://" + api.Addr() + "/api/workflows/" + instance.ID + "/report")
	if err != nil {
		t.Fatalf("get report: %v", err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("expected 200, got %d", resp.StatusCode)
	}

	var body struct {
		Content                string   `json:"content"`
		MarkdownPath           string   `json:"markdownPath"`
		DocxPath               string   `json:"docxPath"`
		AssignmentSnapshotPath string   `json:"assignmentSnapshotPath"`
		PlanPath               string   `json:"planPath"`
		AssignmentRequirement  string   `json:"assignmentRequirement"`
		PlanItems              []string `json:"planItems"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&body); err != nil {
		t.Fatalf("decode report: %v", err)
	}
	if body.Content == "" || body.MarkdownPath == "" || body.DocxPath == "" {
		t.Fatalf("expected report content and artifact paths, got %#v", body)
	}
	if body.AssignmentSnapshotPath == "" || body.PlanPath == "" {
		t.Fatalf("expected assignment and plan artifact paths, got %#v", body)
	}
	if body.AssignmentRequirement == "" || len(body.PlanItems) == 0 {
		t.Fatalf("expected assignment requirement and plan items, got %#v", body)
	}

	reader, err := zip.OpenReader(body.DocxPath)
	if err != nil {
		t.Fatalf("open docx: %v", err)
	}
	defer reader.Close()

	entries := map[string]bool{}
	for _, file := range reader.File {
		entries[file.Name] = true
	}
	for _, required := range []string{
		"word/document.xml",
		"word/styles.xml",
		"word/numbering.xml",
		"word/footer1.xml",
		"word/_rels/document.xml.rels",
	} {
		if !entries[required] {
			t.Fatalf("expected docx entry %q", required)
		}
	}

	if _, err := os.Stat(body.MarkdownPath); err != nil {
		t.Fatalf("expected markdown artifact to exist: %v", err)
	}

	for _, suffix := range []string{"report.txt", "report.md", "report.docx"} {
		downloadResp, err := http.Get("http://" + api.Addr() + "/api/workflows/" + instance.ID + "/" + suffix)
		if err != nil {
			t.Fatalf("download %s: %v", suffix, err)
		}
		downloadResp.Body.Close()
		if got := downloadResp.Header.Get("Content-Disposition"); got == "" {
			t.Fatalf("expected download header for %s", suffix)
		}
		if downloadResp.StatusCode != http.StatusOK {
			t.Fatalf("expected 200 for %s, got %d", suffix, downloadResp.StatusCode)
		}
	}
}
