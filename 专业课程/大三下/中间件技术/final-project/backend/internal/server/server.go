package server

import (
	"context"
	"encoding/json"
	"fmt"
	"html/template"
	"io"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"

	"final-project/backend/internal/assignment"
	"final-project/backend/internal/engine"
	"final-project/backend/internal/llm"
	"final-project/backend/internal/runtimefs"
	"final-project/backend/internal/workflow"
)

type Server struct {
	addr          string
	engine        *engine.Engine
	def           workflow.Definition
	llmConfigPath string
	listener      net.Listener
	httpSrv       *http.Server
}

type workflowRequest struct {
	Name          string   `json:"name"`
	CourseType    string   `json:"courseType"`
	Source        string   `json:"source"`
	Requirement   string   `json:"requirement"`
	Skills        []string `json:"skills"`
	WorkspacePath string   `json:"workspacePath"`
}

type reportResponse struct {
	Content                string   `json:"content"`
	MarkdownPath           string   `json:"markdownPath,omitempty"`
	DocxPath               string   `json:"docxPath,omitempty"`
	Directory              string   `json:"directory,omitempty"`
	WorkspacePath          string   `json:"workspacePath,omitempty"`
	AssignmentSnapshotPath string   `json:"assignmentSnapshotPath,omitempty"`
	PlanPath               string   `json:"planPath,omitempty"`
	ReviewPath             string   `json:"reviewPath,omitempty"`
	ArchivePath            string   `json:"archivePath,omitempty"`
	AssignmentRequirement  string   `json:"assignmentRequirement,omitempty"`
	AssignmentSource       string   `json:"assignmentSource,omitempty"`
	PlanItems              []string `json:"planItems,omitempty"`
	ReviewStatus           string   `json:"reviewStatus,omitempty"`
	ReviewNotes            []string `json:"reviewNotes,omitempty"`
	AnalysisPath           string   `json:"analysisPath,omitempty"`
	ResearchPath           string   `json:"researchPath,omitempty"`
	SolutionPath           string   `json:"solutionPath,omitempty"`
	StyleProfilePath       string   `json:"styleProfilePath,omitempty"`
	SolutionDraft          string   `json:"solutionDraft,omitempty"`
	ResearchNotes          string   `json:"researchNotes,omitempty"`
	AgentRuns              any      `json:"agentRuns,omitempty"`
	GeneratedArtifacts     []string `json:"generatedArtifacts,omitempty"`
}

func New(addr string, eng *engine.Engine, def workflow.Definition) *Server {
	return &Server{addr: addr, engine: eng, def: def}
}

func (s *Server) SetLLMConfigPath(path string) {
	s.llmConfigPath = strings.TrimSpace(path)
}

func (s *Server) Start() error {
	mux := http.NewServeMux()
	mux.HandleFunc("/", s.handlePage)
	mux.HandleFunc("/api/runtime", s.handleRuntime)
	mux.HandleFunc("/api/runtime/config", s.handleRuntimeConfig)
	mux.HandleFunc("/api/services", s.handleServices)
	mux.HandleFunc("/api/workspaces", s.handleWorkspaces)
	mux.HandleFunc("/api/fs/browse", s.handleBrowseFS)
	mux.HandleFunc("/api/fs/file", s.handlePreviewFile)
	mux.HandleFunc("/api/uploads/assignment", s.handleAssignmentUpload)
	mux.HandleFunc("/api/workflows", s.handleWorkflows)
	mux.HandleFunc("/api/workflows/", s.handleWorkflow)
	mux.HandleFunc("/api/approvals", s.handleApprovals)
	mux.HandleFunc("/api/approvals/", s.handleResolveApproval)

	listener, err := net.Listen("tcp", s.addr)
	if err != nil {
		return err
	}
	s.listener = listener
	s.httpSrv = &http.Server{Handler: withCORS(mux)}
	go func() {
		_ = s.httpSrv.Serve(listener)
	}()
	s.addr = listener.Addr().String()
	return nil
}

func (s *Server) Close() error {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	if s.httpSrv != nil {
		return s.httpSrv.Shutdown(ctx)
	}
	return nil
}

func (s *Server) Addr() string {
	return s.addr
}

func (s *Server) Engine() *engine.Engine {
	return s.engine
}

func (s *Server) handleWorkflows(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodGet:
		writeJSON(w, s.engine.List())
	case http.MethodPost:
		def, ctx, err := s.buildWorkflowFromRequest(r)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		instance := s.engine.SubmitWithContext(def, ctx)
		writeJSON(w, instance)
	default:
		w.WriteHeader(http.StatusMethodNotAllowed)
	}
}

func (s *Server) buildWorkflowFromRequest(r *http.Request) (workflow.Definition, map[string]any, error) {
	if r.Body == nil || r.ContentLength == 0 {
		defaultWorkspace, err := runtimefs.DefaultWorkspace()
		if err != nil {
			return workflow.Definition{}, nil, err
		}
		return s.def, map[string]any{
			"workspacePath": defaultWorkspace.Path,
			"workspaceName": defaultWorkspace.Name,
		}, nil
	}

	var req workflowRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		return workflow.Definition{}, nil, err
	}

	name := strings.TrimSpace(req.Name)
	if name == "" {
		name = s.def.Name
	}

	workspacePath, err := runtimefs.ResolveDirectory(req.WorkspacePath)
	if err != nil {
		return workflow.Definition{}, nil, err
	}

	source := strings.TrimSpace(req.Source)
	requirement := strings.TrimSpace(req.Requirement)
	if source == "" && requirement == "" {
		source = "source: inline; requirement: 完成课程作业"
	} else if requirement != "" {
		if source == "" {
			source = "source: inline"
		}
		source += "; requirement: " + requirement
	}

	def := workflow.Definition{
		Name: name,
		Nodes: []workflow.Node{
			{ID: "ingest", Type: workflow.NodeTask, Action: "react_ingest", Value: source},
			{ID: "analyze", Type: workflow.NodeTask, Action: "react_analyze"},
			{ID: "style", Type: workflow.NodeTask, Action: "react_style"},
			{ID: "plan", Type: workflow.NodeTask, Action: "react_plan"},
			{ID: "research", Type: workflow.NodeTask, Action: "react_research"},
			{ID: "execute", Type: workflow.NodeTask, Action: "react_execute"},
			{ID: "report", Type: workflow.NodeTask, Action: "react_report"},
			{ID: "review", Type: workflow.NodeTask, Action: "react_review"},
			{ID: "revise", Type: workflow.NodeTask, Action: "react_revise"},
			{ID: "approve", Type: workflow.NodeApproval, Message: "请确认作业执行结果、报告草稿与审核结论，然后决定是否继续归档。"},
			{ID: "archive", Type: workflow.NodeTask, Action: "react_archive"},
		},
	}

	ctx := map[string]any{
		"workspacePath": workspacePath,
		"workspaceName": filepath.Base(workspacePath),
	}
	if courseType := strings.TrimSpace(req.CourseType); courseType != "" {
		ctx["courseType"] = courseType
	}
	if len(req.Skills) > 0 {
		ctx["skillProfile"] = append([]string(nil), req.Skills...)
	}
	return def, ctx, nil
}

func (s *Server) handleServices(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	writeJSON(w, s.engine.ListServices())
}

func (s *Server) handleRuntime(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	writeJSON(w, s.engine.RuntimeStatusWithConfigPath(s.llmConfigPath))
}

func (s *Server) handleRuntimeConfig(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodGet:
		if strings.TrimSpace(s.llmConfigPath) == "" {
			http.Error(w, "llm config file is not enabled", http.StatusNotImplemented)
			return
		}

		cfg, err := llm.LoadConfigFile(s.llmConfigPath)
		if err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		writeJSON(w, cfg.Status(s.llmConfigPath))
	case http.MethodPost:
		if strings.TrimSpace(s.llmConfigPath) == "" {
			http.Error(w, "llm config file is not enabled", http.StatusNotImplemented)
			return
		}

		var req struct {
			Provider string `json:"provider"`
			BaseURL  string `json:"baseUrl"`
			APIKey   string `json:"apiKey"`
			Model    string `json:"model"`
		}
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}

		existing, err := llm.LoadConfigFile(s.llmConfigPath)
		if err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		if strings.TrimSpace(req.APIKey) == "" {
			req.APIKey = existing.APIKey
		}

		cfg := llm.LoadConfig(req.Provider, req.BaseURL, req.APIKey, req.Model)
		if err := llm.SaveConfigFile(s.llmConfigPath, cfg); err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		s.engine.UpdateLLMConfig(cfg)
		writeJSON(w, cfg.Status(s.llmConfigPath))
	default:
		w.WriteHeader(http.StatusMethodNotAllowed)
	}
}

func (s *Server) handleWorkspaces(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	workspaces, err := runtimefs.CandidateWorkspaces()
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	writeJSON(w, workspaces)
}

func (s *Server) handleBrowseFS(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	result, err := runtimefs.Browse(r.URL.Query().Get("path"))
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	writeJSON(w, result)
}

func (s *Server) handlePreviewFile(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	path, err := runtimefs.ResolveExistingFile(r.URL.Query().Get("path"))
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	preview, err := assignment.PreviewFile(path)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	writeJSON(w, preview)
}

func (s *Server) handleAssignmentUpload(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}

	workspacePath, err := runtimefs.ResolveDirectory(r.URL.Query().Get("workspacePath"))
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}

	file, header, err := r.FormFile("file")
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	defer file.Close()

	dir := filepath.Join(workspacePath, ".workflow-runtime", "uploads")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}

	fileName := sanitizeFileName(header.Filename)
	path := filepath.Join(dir, fileName)
	out, err := os.Create(path)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	defer out.Close()

	if _, err := io.Copy(out, file); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}

	preview, err := assignment.PreviewFile(path)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	writeJSON(w, map[string]any{
		"path":          preview.Path,
		"fileName":      preview.FileName,
		"sourceType":    preview.SourceType,
		"extractedText": preview.ExtractedText,
		"preview":       preview.Preview,
		"warning":       preview.Warning,
		"workspacePath": workspacePath,
		"workspaceName": filepath.Base(workspacePath),
	})
}

func withCORS(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Allow-Headers", "Content-Type")
		w.Header().Set("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
		if r.Method == http.MethodOptions {
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

func (s *Server) handleWorkflow(w http.ResponseWriter, r *http.Request) {
	id := strings.TrimPrefix(r.URL.Path, "/api/workflows/")
	switch {
	case strings.HasSuffix(id, "/report"):
		s.handleWorkflowReport(w, strings.TrimSuffix(id, "/report"))
	case strings.HasSuffix(id, "/report.txt"):
		s.handleWorkflowTextDownload(w, strings.TrimSuffix(id, "/report.txt"))
	case strings.HasSuffix(id, "/report.md"):
		s.handleWorkflowFileDownload(w, r, strings.TrimSuffix(id, "/report.md"), "reportMarkdownPath", "text/markdown; charset=utf-8")
	case strings.HasSuffix(id, "/report.docx"):
		s.handleWorkflowFileDownload(w, r, strings.TrimSuffix(id, "/report.docx"), "reportDocxPath", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
	case id == "":
		w.WriteHeader(http.StatusNotFound)
	default:
		writeJSON(w, s.engine.Get(id))
	}
}

func (s *Server) handleWorkflowReport(w http.ResponseWriter, id string) {
	instance := s.engine.Get(id)
	content, _ := instance.Context["reportDraft"].(string)
	markdownPath, _ := instance.Context["reportMarkdownPath"].(string)
	docxPath, _ := instance.Context["reportDocxPath"].(string)
	directory, _ := instance.Context["reportDirectory"].(string)
	workspacePath, _ := instance.Context["workspacePath"].(string)
	assignmentSnapshotPath, _ := instance.Context["assignmentSnapshotPath"].(string)
	planPath, _ := instance.Context["planPath"].(string)
	reviewPath, _ := instance.Context["reviewPath"].(string)
	archivePath, _ := instance.Context["archivePath"].(string)
	assignmentRequirement, _ := instance.Context["assignmentRequirement"].(string)
	assignmentSource, _ := instance.Context["assignmentSource"].(string)
	planItems, _ := instance.Context["plan"].([]string)
	reviewStatus, _ := instance.Context["reviewStatus"].(string)
	reviewNotes, _ := instance.Context["reviewNotes"].([]string)
	analysisPath, _ := instance.Context["analysisPath"].(string)
	researchPath, _ := instance.Context["researchPath"].(string)
	solutionPath, _ := instance.Context["solutionPath"].(string)
	styleProfilePath, _ := instance.Context["styleProfilePath"].(string)
	solutionDraft, _ := instance.Context["solutionDraft"].(string)
	researchNotes, _ := instance.Context["researchNotes"].(string)
	generatedArtifacts, _ := instance.Context["generatedArtifacts"].([]string)

	writeJSON(w, reportResponse{
		Content:                content,
		MarkdownPath:           markdownPath,
		DocxPath:               docxPath,
		Directory:              directory,
		WorkspacePath:          workspacePath,
		AssignmentSnapshotPath: assignmentSnapshotPath,
		PlanPath:               planPath,
		ReviewPath:             reviewPath,
		ArchivePath:            archivePath,
		AssignmentRequirement:  assignmentRequirement,
		AssignmentSource:       assignmentSource,
		PlanItems:              planItems,
		ReviewStatus:           reviewStatus,
		ReviewNotes:            reviewNotes,
		AnalysisPath:           analysisPath,
		ResearchPath:           researchPath,
		SolutionPath:           solutionPath,
		StyleProfilePath:       styleProfilePath,
		SolutionDraft:          solutionDraft,
		ResearchNotes:          researchNotes,
		AgentRuns:              instance.Context["agentRuns"],
		GeneratedArtifacts:     generatedArtifacts,
	})
}

func (s *Server) handleWorkflowTextDownload(w http.ResponseWriter, id string) {
	instance := s.engine.Get(id)
	content, _ := instance.Context["reportDraft"].(string)
	if strings.TrimSpace(content) == "" {
		http.Error(w, "report not found", http.StatusNotFound)
		return
	}
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	w.Header().Set("Content-Disposition", `attachment; filename="report-`+id+`.txt"`)
	_, _ = w.Write([]byte(content))
}

func (s *Server) handleWorkflowFileDownload(w http.ResponseWriter, r *http.Request, id string, contextKey string, contentType string) {
	instance := s.engine.Get(id)
	path, _ := instance.Context[contextKey].(string)
	if strings.TrimSpace(path) == "" {
		http.Error(w, "report artifact not found", http.StatusNotFound)
		return
	}
	w.Header().Set("Content-Type", contentType)
	w.Header().Set("Content-Disposition", `attachment; filename="`+filepath.Base(path)+`"`)
	http.ServeFile(w, r, path)
}

func (s *Server) handleApprovals(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, s.engine.ListApprovals())
}

func (s *Server) handleResolveApproval(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}

	id := strings.TrimPrefix(r.URL.Path, "/api/approvals/")
	if !strings.HasSuffix(id, "/resolve") {
		w.WriteHeader(http.StatusNotFound)
		return
	}
	approvalID := strings.TrimSuffix(id, "/resolve")

	var body struct {
		Action string `json:"action"`
	}
	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	if body.Action != "approve" && body.Action != "reject" {
		http.Error(w, "action must be approve or reject", http.StatusBadRequest)
		return
	}

	if err := s.engine.ResolveApproval(approvalID, body.Action == "approve"); err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	if body.Action == "approve" {
		s.engine.ContinueApprovedWorkflows()
	}
	writeJSON(w, map[string]string{"status": body.Action})
}

func (s *Server) handlePage(w http.ResponseWriter, _ *http.Request) {
	page := struct {
		Name string
	}{
		Name: s.def.Name,
	}

	const tpl = `<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Workflow Dashboard</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; color: #111827; background: #f8fafc; }
    .wrap { max-width: 1180px; margin: 0 auto; }
    .grid { display: grid; grid-template-columns: 2fr 1fr; gap: 16px; }
    .panel { background: white; border: 1px solid #dbe3ef; border-radius: 8px; padding: 16px; }
    button { border: 1px solid #cbd5e1; background: #eff6ff; border-radius: 6px; padding: 8px 12px; cursor: pointer; }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; }
    th, td { border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }
    code { background: #eff6ff; padding: 2px 4px; border-radius: 4px; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Workflow Dashboard</h1>
    <p><code>{{.Name}}</code></p>
    <button id="start">Start Workflow</button>
    <div class="grid" style="margin-top: 16px;">
      <div class="panel">
        <h2>Workflows</h2>
        <table>
          <thead><tr><th>id</th><th>state</th><th>nodes</th></tr></thead>
          <tbody id="workflows"></tbody>
        </table>
      </div>
      <div class="panel">
        <h2>Approvals</h2>
        <div id="approvals"></div>
      </div>
    </div>
  </div>
  <script>
    async function refresh() {
      const workflows = await fetch('/api/workflows').then(r => r.json());
      const approvals = await fetch('/api/approvals').then(r => r.json());

      document.getElementById('workflows').innerHTML = workflows.map(w => {
        const nodes = w.nodes.map(n => n.id + ': ' + n.state).join('<br>');
        return '<tr><td><code>' + w.id + '</code></td><td>' + w.state + '</td><td>' + nodes + '</td></tr>';
      }).join('') || '<tr><td colspan="3">no workflows</td></tr>';

      document.getElementById('approvals').innerHTML = approvals.map(a => {
        const disabled = a.status !== 'pending' ? 'disabled' : '';
        return '<div style="border:1px solid #e5e7eb;border-radius:8px;padding:12px;margin-bottom:12px;">' +
          '<div><code>' + a.id + '</code></div>' +
          '<div style="margin:8px 0;">' + a.message + '</div>' +
          '<div>status: ' + a.status + '</div>' +
          '<div style="margin-top:8px; display:flex; gap:8px;">' +
            '<button ' + disabled + ' onclick="resolveApproval(\'' + a.id + '\',\'approve\')">Approve</button>' +
            '<button ' + disabled + ' onclick="resolveApproval(\'' + a.id + '\',\'reject\')">Reject</button>' +
          '</div>' +
        '</div>';
      }).join('') || '<p>no approvals</p>';
    }

    async function resolveApproval(id, action) {
      await fetch('/api/approvals/' + id + '/resolve', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ action })
      });
      refresh();
    }

    document.getElementById('start').addEventListener('click', async () => {
      await fetch('/api/workflows', { method: 'POST' });
      refresh();
    });

    refresh();
    setInterval(refresh, 1500);
  </script>
</body>
</html>`

	t := template.Must(template.New("page").Parse(tpl))
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	_ = t.Execute(w, page)
}

func sanitizeFileName(name string) string {
	base := filepath.Base(strings.TrimSpace(name))
	if base == "" || base == "." {
		return fmt.Sprintf("assignment-%d.txt", time.Now().UnixMilli())
	}
	return base
}

func writeJSON(w http.ResponseWriter, value any) {
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(value)
}
