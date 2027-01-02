# Lab6 Project - Go Workflow Engine With Approval

`lab6-project` turns the earlier experiments into a lightweight orchestration middleware:

- discover a KV service from `lab5-project`
- execute `SET` and `GET` against `lab4-project`
- create a human-readable summary
- pause on approval
- resume or fail based on approval action

## API

- `POST /workflows`
- `GET /workflows`
- `GET /workflows/:id`
- `GET /approvals`
- `POST /approvals/:id/resolve`

## Run

1. Start `lab4-project` KV server.
2. Start `lab5-project` registry.
3. Register the KV service with `svcnode`.
4. Start this workflow service:

```bash
go run ./cmd/workflowd -http :19300 -workflow ./configs/exp6-demo.yaml
```

Open:

- `http://127.0.0.1:19300/`

## Notes

- The UI is intentionally minimal and polling-based.
- The engine supports sequential `task` and `approval` nodes.
- The default workflow is fixed to the cross-lab demo chain for the course narrative.
