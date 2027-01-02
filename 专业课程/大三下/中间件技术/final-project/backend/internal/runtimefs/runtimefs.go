package runtimefs

import (
	"fmt"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

const envRuntimeDir = "FINAL_PROJECT_RUNTIME_DIR"

type Workspace struct {
	Name string `json:"name"`
	Path string `json:"path"`
}

type Entry struct {
	Name string `json:"name"`
	Path string `json:"path"`
	Kind string `json:"kind"`
}

type BrowseResult struct {
	RootPath    string  `json:"rootPath"`
	CurrentPath string  `json:"currentPath"`
	ParentPath  string  `json:"parentPath,omitempty"`
	Entries     []Entry `json:"entries"`
}

func BaseDir() string {
	if dir := os.Getenv(envRuntimeDir); dir != "" {
		return dir
	}

	cwd, err := os.Getwd()
	if err != nil {
		return filepath.Join(".", "runtime")
	}
	return filepath.Join(cwd, "runtime")
}

func UploadDir() string {
	return filepath.Join(BaseDir(), "uploads")
}

func ReportDir(workspacePath string, workflowID string) string {
	base := BaseDir()
	if strings.TrimSpace(workspacePath) != "" {
		base = filepath.Join(workspacePath, ".workflow-runtime")
	}
	return filepath.Join(base, "reports", workflowID)
}

func CandidateWorkspaces() ([]Workspace, error) {
	root, err := RootDir()
	if err != nil {
		return nil, err
	}

	entries, err := os.ReadDir(root)
	if err != nil {
		return nil, fmt.Errorf("read workspace root: %w", err)
	}

	workspaces := make([]Workspace, 0)
	for _, entry := range entries {
		if !entry.IsDir() {
			continue
		}
		name := entry.Name()
		if shouldSkip(name) {
			continue
		}
		path := filepath.Join(root, name)
		workspaces = append(workspaces, Workspace{Name: name, Path: path})
	}

	sort.Slice(workspaces, func(i, j int) bool {
		return strings.ToLower(workspaces[i].Name) < strings.ToLower(workspaces[j].Name)
	})
	return workspaces, nil
}

func DefaultWorkspace() (Workspace, error) {
	candidates, err := CandidateWorkspaces()
	if err != nil {
		return Workspace{}, err
	}
	for _, workspace := range candidates {
		if workspace.Name == "final-project" {
			return workspace, nil
		}
	}
	if len(candidates) == 0 {
		return Workspace{}, fmt.Errorf("no workspaces found")
	}
	return candidates[0], nil
}

func ResolveWorkspace(path string) (Workspace, error) {
	dir, err := ResolveDirectory(path)
	if err != nil {
		return Workspace{}, err
	}
	return Workspace{Name: filepath.Base(dir), Path: dir}, nil
}

func ResolveDirectory(path string) (string, error) {
	if strings.TrimSpace(path) == "" {
		workspace, err := DefaultWorkspace()
		if err != nil {
			return "", err
		}
		return workspace.Path, nil
	}

	resolved, err := ResolvePath(path)
	if err != nil {
		return "", err
	}

	info, statErr := os.Stat(resolved)
	switch {
	case statErr == nil && info.IsDir():
		return resolved, nil
	case statErr == nil:
		return "", fmt.Errorf("%q is a file, not a directory", resolved)
	case os.IsNotExist(statErr):
		parent := filepath.Dir(resolved)
		parentResolved, err := ResolvePath(parent)
		if err != nil {
			return "", err
		}
		parentInfo, err := os.Stat(parentResolved)
		if err != nil || !parentInfo.IsDir() {
			return "", fmt.Errorf("directory parent %q does not exist", parentResolved)
		}
		return resolved, nil
	default:
		return "", fmt.Errorf("stat directory: %w", statErr)
	}
}

func ResolveExistingFile(path string) (string, error) {
	resolved, err := ResolvePath(path)
	if err != nil {
		return "", err
	}
	info, err := os.Stat(resolved)
	if err != nil {
		return "", err
	}
	if info.IsDir() {
		return "", fmt.Errorf("%q is a directory, not a file", resolved)
	}
	return resolved, nil
}

func Browse(path string) (BrowseResult, error) {
	root, err := RootDir()
	if err != nil {
		return BrowseResult{}, err
	}

	current := root
	if strings.TrimSpace(path) != "" {
		current, err = ResolveDirectory(path)
		if err != nil {
			return BrowseResult{}, err
		}
		if info, statErr := os.Stat(current); statErr != nil || !info.IsDir() {
			return BrowseResult{}, fmt.Errorf("%q is not an existing directory", current)
		}
	}

	entries, err := os.ReadDir(current)
	if err != nil {
		return BrowseResult{}, fmt.Errorf("read directory: %w", err)
	}

	items := make([]Entry, 0, len(entries))
	for _, entry := range entries {
		if shouldSkip(entry.Name()) {
			continue
		}
		kind := "file"
		if entry.IsDir() {
			kind = "dir"
		}
		items = append(items, Entry{
			Name: entry.Name(),
			Path: filepath.Join(current, entry.Name()),
			Kind: kind,
		})
	}

	sort.Slice(items, func(i, j int) bool {
		if items[i].Kind != items[j].Kind {
			return items[i].Kind == "dir"
		}
		return strings.ToLower(items[i].Name) < strings.ToLower(items[j].Name)
	})

	parent := ""
	if normalizePath(current) != normalizePath(root) {
		parent = filepath.Dir(current)
	}

	return BrowseResult{
		RootPath:    root,
		CurrentPath: current,
		ParentPath:  parent,
		Entries:     items,
	}, nil
}

func RootDir() (string, error) {
	base := BaseDir()
	root := filepath.Dir(base)
	if strings.EqualFold(filepath.Base(root), "backend") {
		root = filepath.Dir(filepath.Dir(root))
	}
	resolved, err := filepath.Abs(root)
	if err != nil {
		return "", fmt.Errorf("resolve workspace root: %w", err)
	}
	return resolved, nil
}

func ResolvePath(path string) (string, error) {
	root, err := RootDir()
	if err != nil {
		return "", err
	}

	raw := strings.TrimSpace(path)
	if raw == "" {
		return root, nil
	}

	candidate := raw
	if !filepath.IsAbs(candidate) {
		candidate = filepath.Join(root, candidate)
	}
	resolved, err := filepath.Abs(candidate)
	if err != nil {
		return "", fmt.Errorf("resolve path: %w", err)
	}
	if !isWithinRoot(root, resolved) {
		return "", fmt.Errorf("path %q is not within the allowed workspace root", resolved)
	}
	return resolved, nil
}

func isWithinRoot(root string, candidate string) bool {
	rootNorm := normalizePath(root)
	candidateNorm := normalizePath(candidate)
	if rootNorm == candidateNorm {
		return true
	}
	rootWithSep := rootNorm
	if !strings.HasSuffix(rootWithSep, string(filepath.Separator)) {
		rootWithSep += string(filepath.Separator)
	}
	return strings.HasPrefix(candidateNorm, rootWithSep)
}

func shouldSkip(name string) bool {
	return strings.HasPrefix(name, ".") || strings.EqualFold(name, "incoming-shots")
}

func normalizePath(path string) string {
	cleaned := filepath.Clean(strings.TrimSpace(path))
	return strings.ToLower(cleaned)
}
