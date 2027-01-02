# Final Project Backend Status - Go Backend + TS Frontend

This note records the current final-project direction after clarifying that experiment 6 is the final project requirement itself.

## Current Position

The previous TypeScript project expressed useful ideas:

- workflow orchestration
- approval handling
- service discovery concepts
- dashboard visualization

The real backend is now the Go workflow engine under `final-project/backend`.

## New Direction

Treat the TS frontend as the dashboard shell, and keep backend responsibility in Go.

### Backend capability mapping

- `lab4-project`
  - becomes KV state and artifact storage
  - can later hold generated outputs, workflow scratch state, or cached results

- `lab5-project`
  - becomes service registration and discovery
  - allows the workflow layer to find runnable backend components dynamically

- `lab6-project`
  - is the final project core: workflow orchestration and approval management

## Recommended Near-Term Structure

Keep `final-project/dashboard` as the UI entry.

The backend workspace now exists:

```text
final-project/
  dashboard/          # existing React dashboard
  backend/            # Go backend workspace
```

Suggested backend packages:

- `backend/cmd/workflowd`
- `backend/internal/workflow`
- `backend/internal/engine`
- `backend/internal/clients`
- `backend/internal/server`

## API Contract to Preserve

The frontend should converge toward these endpoints:

- `GET /api/services`
- `GET /api/workflows`
- `POST /api/workflows`
- `GET /api/workflows/:id`
- `GET /api/approvals`
- `POST /api/approvals/:id/resolve`

Optional later addition:

- `GET /ws`

Polling is acceptable first. WebSocket can come back after the Go backend is stable.

## Practical Migration Order

1. Keep the current TS dashboard.
2. Use `lab6-project` as the first real backend seed.
3. Replace mock discovery with calls into `lab5-project` logic.
4. Replace mock state or output storage with `lab4-project` logic.
5. Point the dashboard to the new Go API.
6. Retire or archive the TypeScript mock backend after the dashboard is fully switched over.

## What Not To Do Yet

- do not port every TS mock agent concept immediately
- do not rebuild a full multi-agent platform before the Go backend path is stable
- do not force WebSocket support before the polling dashboard and approval flow are solid
