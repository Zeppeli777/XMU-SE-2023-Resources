package tools

import (
	"os"
	"path/filepath"
	"testing"
)

func TestMaterializeGeneratedFilesKeepsWritesInsideWorkflowDirectory(t *testing.T) {
	workspace := t.TempDir()
	ctx := Context{"workspacePath": workspace, "workflowID": "wf-safe"}
	solution := "" +
		"```go filename=cmd/main.go\npackage main\n```\n" +
		"```go filename=../escape.go\npackage escape\n```\n"

	paths, err := materializeGeneratedFiles(ctx, solution)
	if err != nil {
		t.Fatalf("materialize generated files: %v", err)
	}
	if len(paths) != 1 {
		t.Fatalf("expected one safe file, got %#v", paths)
	}
	want := filepath.Join(workspace, ".workflow-runtime", "reports", "wf-safe", "generated", "cmd", "main.go")
	if paths[0] != want {
		t.Fatalf("expected %q, got %q", want, paths[0])
	}
	if _, err := os.Stat(want); err != nil {
		t.Fatalf("expected generated file: %v", err)
	}
	if _, err := os.Stat(filepath.Join(workspace, ".workflow-runtime", "reports", "wf-safe", "escape.go")); !os.IsNotExist(err) {
		t.Fatalf("unsafe parent path should not be written")
	}
}
