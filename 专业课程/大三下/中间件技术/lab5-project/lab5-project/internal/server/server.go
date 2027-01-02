package server

import (
	"bufio"
	"context"
	"encoding/json"
	"fmt"
	"html/template"
	"net"
	"net/http"
	"os"
	"strings"
	"sync"
	"time"

	"lab5-project/internal/protocol"
	"lab5-project/internal/registry"
)

type Config struct {
	TCPAddr  string
	HTTPAddr string
}

type Server struct {
	cfg         Config
	registry    *registry.Registry
	tcpListener net.Listener
	httpServer  *http.Server
	mu          sync.Mutex
	recent      []string
}

func New(cfg Config, reg *registry.Registry) *Server {
	return &Server{cfg: cfg, registry: reg}
}

func (s *Server) Start() error {
	tcpListener, err := net.Listen("tcp", s.cfg.TCPAddr)
	if err != nil {
		return err
	}
	s.tcpListener = tcpListener

	httpMux := http.NewServeMux()
	httpMux.HandleFunc("/", s.handleStatusPage)
	httpMux.HandleFunc("/api/status", s.handleStatusAPI)

	httpListener, err := net.Listen("tcp", s.cfg.HTTPAddr)
	if err != nil {
		_ = s.tcpListener.Close()
		return err
	}
	s.httpServer = &http.Server{Handler: httpMux}

	go s.serveTCP()
	go func() {
		_ = s.httpServer.Serve(httpListener)
	}()

	s.cfg.TCPAddr = tcpListener.Addr().String()
	s.cfg.HTTPAddr = httpListener.Addr().String()
	return nil
}

func (s *Server) Close() error {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	var tcpErr error
	if s.tcpListener != nil {
		tcpErr = s.tcpListener.Close()
	}
	if s.httpServer != nil {
		_ = s.httpServer.Shutdown(ctx)
	}
	return tcpErr
}

func (s *Server) TCPAddr() string  { return s.cfg.TCPAddr }
func (s *Server) HTTPAddr() string { return s.cfg.HTTPAddr }

func (s *Server) serveTCP() {
	for {
		conn, err := s.tcpListener.Accept()
		if err != nil {
			return
		}
		go s.handleConn(conn)
	}
}

func (s *Server) handleConn(conn net.Conn) {
	defer conn.Close()
	scanner := bufio.NewScanner(conn)
	writer := bufio.NewWriter(conn)
	for scanner.Scan() {
		line := strings.TrimSpace(scanner.Text())
		if line == "" {
			continue
		}
		response := s.execute(line)
		if _, err := writer.WriteString(response + "\n"); err != nil {
			return
		}
		if err := writer.Flush(); err != nil {
			return
		}
	}
}

func (s *Server) execute(line string) string {
	cmd, err := protocol.Parse(line)
	if err != nil {
		return "-ERR " + err.Error()
	}
	s.appendRecent(line)

	switch cmd.Name {
	case "REGISTER":
		instance, err := s.registry.Register(cmd.Service, cmd.Host, cmd.Port, cmd.MetaJSON)
		if err != nil {
			return "-ERR " + err.Error()
		}
		return "+OK " + instance.ID
	case "HEARTBEAT":
		if s.registry.Heartbeat(cmd.InstanceID) {
			return "+OK"
		}
		return "-ERR unknown instance"
	case "DEREGISTER":
		if s.registry.Deregister(cmd.InstanceID) {
			return ":1"
		}
		return ":0"
	case "DISCOVER":
		instances := s.registry.Discover(cmd.Service)
		if len(instances) == 0 {
			return "$nil"
		}
		payload, _ := json.Marshal(instances)
		return "$" + string(payload)
	case "LIST":
		payload, _ := json.Marshal(s.registry.Snapshot())
		return "$" + string(payload)
	default:
		return "-ERR unsupported command"
	}
}

func (s *Server) handleStatusAPI(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(struct {
		Snapshot registry.Snapshot `json:"snapshot"`
		Recent   []string          `json:"recent"`
	}{
		Snapshot: s.registry.Snapshot(),
		Recent:   s.recentCommands(),
	})
}

func (s *Server) handleStatusPage(w http.ResponseWriter, _ *http.Request) {
	page := struct {
		GeneratedAt time.Time
		Snapshot    registry.Snapshot
		Recent      []string
		HostName    string
	}{
		GeneratedAt: time.Now(),
		Snapshot:    s.registry.Snapshot(),
		Recent:      s.recentCommands(),
		HostName:    hostname(),
	}

	const tpl = `<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Registry Status</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; color: #1f2937; background: #f8fafc; }
    .wrap { max-width: 1080px; margin: 0 auto; }
    .panel { background: white; border: 1px solid #dbe3ef; border-radius: 8px; padding: 16px; margin-bottom: 16px; }
    table { width: 100%; border-collapse: collapse; }
    td, th { border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; vertical-align: top; }
    code { background: #eff6ff; padding: 2px 4px; border-radius: 4px; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Registry Status</h1>
    <p>host: <code>{{.HostName}}</code> | generated: <code>{{.GeneratedAt.Format "2006-01-02 15:04:05"}}</code></p>
    <div class="panel">
      <h2>Services</h2>
      {{if .Snapshot.Services}}
      <table>
        <thead><tr><th>service</th><th>instance</th><th>address</th><th>lease deadline</th></tr></thead>
        <tbody>
          {{range .Snapshot.Services}}
            {{range .Instances}}
            <tr>
              <td>{{.Service}}</td>
              <td><code>{{.ID}}</code></td>
              <td><code>{{.Host}}:{{.Port}}</code></td>
              <td><code>{{.LeaseDeadline}}</code></td>
            </tr>
            {{end}}
          {{end}}
        </tbody>
      </table>
      {{else}}<p>no registered services</p>{{end}}
    </div>
    <div class="panel">
      <h2>Recent Commands</h2>
      {{if .Recent}}
        <table><tbody>{{range .Recent}}<tr><td><code>{{.}}</code></td></tr>{{end}}</tbody></table>
      {{else}}<p>no commands yet</p>{{end}}
    </div>
  </div>
</body>
</html>`

	t := template.Must(template.New("status").Parse(tpl))
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	_ = t.Execute(w, page)
}

func (s *Server) appendRecent(command string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	entry := fmt.Sprintf("%s | %s", time.Now().Format("15:04:05"), command)
	s.recent = append([]string{entry}, s.recent...)
	if len(s.recent) > 12 {
		s.recent = s.recent[:12]
	}
}

func (s *Server) recentCommands() []string {
	s.mu.Lock()
	defer s.mu.Unlock()
	out := make([]string, len(s.recent))
	copy(out, s.recent)
	return out
}

func hostname() string {
	name, err := os.Hostname()
	if err != nil {
		return "unknown"
	}
	return name
}
