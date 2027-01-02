# Lab4 Project - Go TCP KV Service

`lab4-project` implements a lightweight stateful middleware service that grows naturally out of `lab2-project`.

It provides:

- a TCP text protocol
- in-memory KV storage
- lazy expiration plus a janitor loop
- JSON snapshot persistence
- a CLI client
- a read-only status page for demos and screenshots

## Layout

- `cmd/kvserver`: TCP server plus status page
- `cmd/kvcli`: command-line client
- `internal/protocol`: command parsing
- `internal/store`: KV state, TTL, snapshot logic
- `internal/server`: TCP and HTTP serving
- `tests`: integration coverage

## Protocol

- `PING`
- `SET <key> <value> [ttl_ms]`
- `GET <key>`
- `DEL <key>`
- `EXPIRE <key> <ttl_ms>`
- `KEYS`
- `SAVE`

Responses:

- `+OK`
- `$<value>`
- `$nil`
- `:<number>`
- `-ERR <message>`

## Run

```bash
go run ./cmd/kvserver -tcp :9100 -http :19100 -snapshot ./data/kv.json
```

In another terminal:

```bash
go run ./cmd/kvcli -addr 127.0.0.1:9100 PING
go run ./cmd/kvcli -addr 127.0.0.1:9100 SET session token123 5000
go run ./cmd/kvcli -addr 127.0.0.1:9100 GET session
```

Status page:

- `http://127.0.0.1:19100/`
- `http://127.0.0.1:19100/api/status`

## Why this follows the earlier labs

- It keeps the custom TCP text protocol flavor from `lab2-project`.
- It turns the earlier message-oriented service idea into a state-oriented middleware service.
- It creates a reusable component for `lab5-project` and `lab6-project`.
