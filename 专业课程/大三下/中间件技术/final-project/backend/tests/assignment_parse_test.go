package tests

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"final-project/backend/internal/assignment"
)

func TestAssignmentParseSupportsTaggedFileSource(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "assignment.txt")
	content := "Finish the course final project and submit the report."
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		t.Fatalf("write file: %v", err)
	}

	parsed, err := assignment.Parse("source: file=" + path)
	if err != nil {
		t.Fatalf("parse assignment: %v", err)
	}
	if parsed.SourceType != "file" {
		t.Fatalf("expected file source type, got %q", parsed.SourceType)
	}
	if parsed.Requirement != content {
		t.Fatalf("expected file content requirement, got %q", parsed.Requirement)
	}
}

func TestAssignmentPreviewReturnsWarningForLegacyDoc(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "legacy.doc")
	if err := os.WriteFile(path, []byte("binary"), 0o644); err != nil {
		t.Fatalf("write file: %v", err)
	}

	preview, err := assignment.PreviewFile(path)
	if err != nil {
		t.Fatalf("preview assignment: %v", err)
	}
	if !strings.Contains(preview.Warning, ".doc") {
		t.Fatalf("expected legacy doc warning, got %q", preview.Warning)
	}
}
