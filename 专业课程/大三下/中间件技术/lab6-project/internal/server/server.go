package server

import (
	"context"
	"encoding/json"
	"html/template"
	"net"
	"net/http"
	"time"

	"lab6-project/internal/engine"
	"lab6-project/internal/workflow"
)

type Server struct {
	addr     string
	engine   *engine.Engine
	def      workflow.Definition
	listener net.Listener
	httpSrv  *http.Server
}

func New(addr string, eng *engine.Engine, def workflow.Definition) *Server {
	return &Server{addr: addr, engine: eng, def: def}
}

func (s *Server) Start() error {
	mux := http.NewServeMux()
	mux.HandleFunc("/", s.handlePage)
	mux.HandleFunc("/api/workflows", s.handleWorkflows)
	mux.HandleFunc("/api/workflows/", s.handleWorkflow)
	mux.HandleFunc("/api/approvals", s.handleApprovals)
	mux.HandleFunc("/api/approvals/", s.handleResolveApproval)

	listener, err := net.Listen("tcp", s.addr)
	if err != nil {
		return err
	}
	s.listener = listener
	s.httpSrv = &http.Server{Handler: mux}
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

func (s *Server) handleWorkflows(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodGet:
		writeJSON(w, s.engine.List())
	case http.MethodPost:
		instance := s.engine.Submit(s.def)
		writeJSON(w, instance)
	default:
		w.WriteHeader(http.StatusMethodNotAllowed)
	}
}

func (s *Server) handleWorkflow(w http.ResponseWriter, r *http.Request) {
	id := r.URL.Path[len("/api/workflows/"):]
	if id == "" {
		w.WriteHeader(http.StatusNotFound)
		return
	}
	writeJSON(w, s.engine.Get(id))
}

func (s *Server) handleApprovals(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, s.engine.ListApprovals())
}

func (s *Server) handleResolveApproval(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		w.WriteHeader(http.StatusMethodNotAllowed)
		return
	}
	id := r.URL.Path[len("/api/approvals/"):]
	if len(id) <= len("/resolve") || id[len(id)-len("/resolve"):] != "/resolve" {
		w.WriteHeader(http.StatusNotFound)
		return
	}
	approvalID := id[:len(id)-len("/resolve")]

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
		s.engine.ContinueApprovedWorkflows(s.def)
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

func writeJSON(w http.ResponseWriter, value any) {
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(value)
}
