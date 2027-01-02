# Lab5 Project - Go Service Registry

`lab5-project` builds a lightweight registry and discovery middleware service.

It continues the course story by:

- reusing the heartbeat idea from `lab1-project`
- keeping the TCP command flavor from `lab2-project`
- adopting the service-oriented packaging style established in `lab4-project`

## Components

- `cmd/registryd`: registry server plus status page
- `cmd/registrycli`: command-line client
- `cmd/svcnode`: simulated service node with auto-register + heartbeat
- `internal/protocol`: command parsing
- `internal/registry`: lease-based registry state
- `internal/server`: TCP and HTTP serving

## Commands

- `REGISTER <service> <host> <port> [meta_json]`
- `HEARTBEAT <instance_id>`
- `DISCOVER <service>`
- `DEREGISTER <instance_id>`
- `LIST`

Responses:

- `+OK <instance_id>`
- `$<json>`
- `$nil`
- `:<number>`
- `-ERR <message>`

## Run

```bash
go run ./cmd/registryd -tcp :9200 -http :19200
```

In another terminal:

```bash
go run ./cmd/svcnode -registry 127.0.0.1:9200 -service kv-store -host 127.0.0.1 -port 9100
go run ./cmd/registrycli -addr 127.0.0.1:9200 DISCOVER kv-store
```

Status page:

- `http://127.0.0.1:19200/`
- `http://127.0.0.1:19200/api/status`
