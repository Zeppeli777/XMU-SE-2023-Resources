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

	"lab4-project/internal/protocol"
	"lab4-project/internal/store"
)

type Config struct {
	TCPAddr       string
	HTTPAddr      string
	CleanupTicker time.Duration
}

type Server struct {
	cfg         Config
	store       *store.Store
	tcpListener net.Listener
	httpServer  *http.Server
	mu          sync.Mutex
	recent      []string
}

func New(cfg Config, kvStore *store.Store) *Server {
	return &Server{cfg: cfg, store: kvStore}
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
	s.cfg.HTTPAddr = httpListener.Addr().String()
	s.cfg.TCPAddr = tcpListener.Addr().String()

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
	case "PING":
		return "+OK"
	case "SET":
		var ttl time.Duration
		if cmd.TTL > 0 {
			ttl = time.Duration(cmd.TTL) * time.Millisecond
		}
		s.store.Set(cmd.Key, cmd.Value, ttl)
		return "+OK"
	case "GET":
		value, ok := s.store.Get(cmd.Key)
		if !ok {
			return "$nil"
		}
		return "$" + value
	case "DEL":
		if s.store.Delete(cmd.Key) {
			return ":1"
		}
		return ":0"
	case "EXPIRE":
		if s.store.Expire(cmd.Key, time.Duration(cmd.TTL)*time.Millisecond) {
			return ":1"
		}
		return ":0"
	case "KEYS":
		keys := s.store.Keys()
		if len(keys) == 0 {
			return "$nil"
		}
		return "$" + strings.Join(keys, ",")
	case "SAVE":
		if err := s.store.Save(); err != nil {
			return "-ERR " + err.Error()
		}
		return "+OK"
	default:
		return "-ERR unsupported command"
	}
}

func (s *Server) handleStatusAPI(w http.ResponseWriter, _ *http.Request) {
	stats := s.store.Stats()
	stats.RecentCommandHint = strings.Join(s.recentCommands(), " | ")
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(stats)
}

func (s *Server) handleStatusPage(w http.ResponseWriter, _ *http.Request) {
	stats := s.store.Stats()
	page := struct {
		GeneratedAt time.Time
		Stats       store.Stats
		Recent      []string
		HostName    string
	}{
		GeneratedAt: time.Now(),
		Stats:       stats,
		Recent:      s.recentCommands(),
		HostName:    hostname(),
	}

	const tpl = `<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>KV Service Status</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; color: #1f2937; background: #f8fafc; }
    .wrap { max-width: 980px; margin: 0 auto; }
    .band { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-bottom: 16px; }
    .panel { background: white; border: 1px solid #dbe3ef; border-radius: 8px; padding: 16px; }
    h1, h2 { margin: 0 0 12px; }
    code, pre { background: #eff6ff; padding: 2px 4px; border-radius: 4px; }
    ul { margin: 0; padding-left: 18px; }
    table { width: 100%; border-collapse: collapse; }
    td, th { border-bottom: 1px solid #e5e7eb; padding: 8px; text-align: left; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>KV Service Status</h1>
    <p>host: <code>{{.HostName}}</code> | generated: <code>{{.GeneratedAt.Format "2006-01-02 15:04:05"}}</code></p>
    <div class="band">
      <div class="panel"><strong>key count</strong><div>{{.Stats.KeyCount}}</div></div>
      <div class="panel"><strong>expiring keys</strong><div>{{.Stats.ExpiringKeyCount}}</div></div>
      <div class="panel"><strong>snapshot path</strong><div><code>{{.Stats.SnapshotPath}}</code></div></div>
    </div>
    <div class="panel">
      <h2>Keys</h2>
      {{if .Stats.Keys}}
      <ul>{{range .Stats.Keys}}<li><code>{{.}}</code></li>{{end}}</ul>
      {{else}}<p>no keys</p>{{end}}
    </div>
    <div class="panel" style="margin-top: 16px;">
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
