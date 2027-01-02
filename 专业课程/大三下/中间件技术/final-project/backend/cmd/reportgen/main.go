package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"

	"final-project/backend/internal/reporting"
)

type output struct {
	MarkdownPath string `json:"markdownPath"`
	DocxPath     string `json:"docxPath"`
	BundleDir    string `json:"bundleDir"`
}

func main() {
	inputPath := flag.String("input", "", "markdown source file")
	workspacePath := flag.String("workspace", ".", "workspace path used for intermediate bundle output")
	workflowID := flag.String("workflow-id", "course-report-build", "workflow id used for intermediate bundle output")
	title := flag.String("title", "中间件课程大作业报告", "document title")
	outputDir := flag.String("output-dir", "outputs", "final artifact output directory")
	baseName := flag.String("base-name", "middleware-final-project-report", "final artifact base name")
	flag.Parse()

	if strings.TrimSpace(*inputPath) == "" {
		fail("missing -input")
	}

	markdownBytes, err := os.ReadFile(*inputPath)
	if err != nil {
		fail("read input: %v", err)
	}

	workspaceAbs, err := filepath.Abs(*workspacePath)
	if err != nil {
		fail("resolve workspace: %v", err)
	}
	outputAbs, err := filepath.Abs(*outputDir)
	if err != nil {
		fail("resolve output dir: %v", err)
	}

	bundle, err := reporting.Export(workspaceAbs, *workflowID, *title, string(markdownBytes))
	if err != nil {
		fail("export report bundle: %v", err)
	}

	if err := os.MkdirAll(outputAbs, 0o755); err != nil {
		fail("create output dir: %v", err)
	}

	finalMarkdownPath := filepath.Join(outputAbs, *baseName+".md")
	finalDocxPath := filepath.Join(outputAbs, *baseName+".docx")

	if err := copyFile(bundle.MarkdownPath, finalMarkdownPath); err != nil {
		fail("copy markdown: %v", err)
	}
	if err := copyFile(bundle.DocxPath, finalDocxPath); err != nil {
		fail("copy docx: %v", err)
	}

	result := output{
		MarkdownPath: finalMarkdownPath,
		DocxPath:     finalDocxPath,
		BundleDir:    bundle.Directory,
	}
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fail("marshal output: %v", err)
	}
	fmt.Println(string(data))
}

func copyFile(src string, dst string) error {
	in, err := os.Open(src)
	if err != nil {
		return err
	}
	defer in.Close()

	out, err := os.Create(dst)
	if err != nil {
		return err
	}
	defer out.Close()

	if _, err := io.Copy(out, in); err != nil {
		return err
	}
	return out.Close()
}

func fail(format string, args ...any) {
	fmt.Fprintf(os.Stderr, format+"\n", args...)
	os.Exit(1)
}
