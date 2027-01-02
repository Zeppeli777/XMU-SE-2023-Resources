# Multi-Agent Assignment Middleware Backend

Go 后端实现了课程大作业的中间件运行时：工作流引擎、状态机、多 Agent ReAct 调度、Tool Registry、人工审批、工作区工件管理、Kimi/OpenAI-compatible 模型适配，以及可选的 TCP KV 和注册中心集成。

## 中间件职责

后端不负责某一道题的固定业务逻辑，而是提供以下可复用能力：

- 接收不同课程和来源的作业要求。
- 按工作流调度不同 Agent 角色。
- 在共享上下文中传递结构化结果。
- 将每个阶段保存为可检查的工件。
- 在失败、模型超时和人工审批时控制状态迁移。
- 通过 Tool Registry 屏蔽模型、文件、文档和服务实现差异。

```text
Workflow API
    -> Engine / State Machine
        -> ReAct Runner
            -> Tool Registry
                -> LLM / Workspace / Report / Registry / KV
```

## 默认工作流

`configs/exp6-demo.yaml` 定义 11 个节点：

1. `react_ingest`：解析作业来源和要求。
2. `react_analyze`：提取交付物、约束和验收标准。
3. `react_style`：从历史 Markdown/TXT 提炼风格画像。
4. `react_plan`：生成执行计划。
5. `react_research`：整理背景、假设和待验证项。
6. `react_execute`：生成解答、实验方案或代码文件。
7. `react_report`：汇总真实产物并导出 Markdown/DOCX。
8. `react_review`：执行质量检查。
9. `react_revise`：根据检查意见修订报告。
10. `approval`：等待人工批准或拒绝。
11. `react_archive`：归档结果并更新风格画像。

Agent 运行模式会记录为 `llm`、`fallback` 或 `deterministic`。模型不可用时流程可以降级运行，但 Dashboard 会明确展示降级，而不是把 fallback 冒充成真实模型结果。

## 使用的中间件

| 能力 | 状态 | 说明 |
| --- | --- | --- |
| 自研 Workflow Engine | 必需 | 项目自身实现的编排中间件核心 |
| 自研 Tool Registry | 必需 | 工具/适配器抽象 |
| 自研 Approval Gateway | 必需 | 人工暂停和恢复 |
| Lab4 TCP KV | 可选 | 远程键值能力 |
| Lab5 Registry | 可选 | 动态服务发现 |

Kimi 是模型服务，ReactFlow 是前端库，OOXML 是文档组件；它们不是本项目被认定为中间件的依据。

## 快速启动

在项目根目录：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1
```

指定其他端口：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-backend.ps1 -Port 19430
```

直接从后端目录启动：

```powershell
go run ./cmd/workflowd -http :19300 -llm-config configs/llm.local.json
```

## LLM 配置

本地配置文件为 `configs/llm.local.json`，已被 Git 忽略：

```json
{
  "provider": "moonshot",
  "baseUrl": "https://api.moonshot.cn/v1",
  "apiKey": "your-api-key",
  "model": "kimi-k2.5"
}
```

也可以在 Dashboard 通过 `/api/runtime/config` 保存配置。状态接口只返回是否已配置 Key，不返回明文。

## 可选 KV 与服务发现

```powershell
go run ./cmd/workflowd `
  -http :19300 `
  -workflow configs/kv-demo.yaml `
  -kv=true `
  -registry 127.0.0.1:9200
```

此模式通过 Lab5 注册中心发现 `kv-store`，再调用 Lab4 TCP KV 完成 SET/GET 校验。默认多 Agent 作业流程不依赖这两个服务。

## HTTP API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/api/workflows` | 列出工作流实例 |
| `POST` | `/api/workflows` | 提交默认或自定义作业 |
| `GET` | `/api/workflows/{id}` | 获取节点和上下文状态 |
| `GET` | `/api/workflows/{id}/report` | 获取报告、Agent 记录和工件路径 |
| `GET` | `/api/workflows/{id}/report.md` | 下载 Markdown |
| `GET` | `/api/workflows/{id}/report.docx` | 下载 DOCX |
| `GET` | `/api/approvals` | 获取审批项 |
| `POST` | `/api/approvals/{id}/resolve` | `approve` 或 `reject` |
| `GET` | `/api/runtime` | 获取 LLM/KV 运行状态 |
| `POST` | `/api/runtime/config` | 更新 LLM 配置 |
| `GET` | `/api/services` | 获取 KV 服务发现状态 |
| `GET` | `/api/workspaces` | 列出候选工作区 |
| `GET` | `/api/fs/browse` | 浏览允许范围内的目录 |
| `POST` | `/api/uploads/assignment` | 上传作业文件 |

自定义请求示例：

```json
{
  "name": "middleware-assignment",
  "courseType": "middleware",
  "source": "source: inline",
  "requirement": "实现多 Agent 工作流并生成代码、测试和课程报告",
  "skills": ["code-generation", "doc-report", "style-memory"],
  "workspacePath": "C:\\workspace\\final-project"
}
```

## 工件目录

每次执行写入：

```text
.workflow-runtime/reports/{workflow-id}/
  assignment.json
  analysis.json
  style-profile.json
  plan.json
  research.md
  solution.md
  generated/
  report.md
  report.docx
  review.json
  archive.json
```

生成文件被限制在本 workflow 的 `generated/` 内，绝对路径和父目录越界会被拒绝。

## 测试

```powershell
go test ./...
```

测试覆盖状态机、审批恢复、多 Agent 工件、报告接口、文件生成路径安全和工作区隔离。项目还使用 Kimi K2.5 做过真实执行验证，生成 Go 源码与测试后执行 `go test ./...` 通过。

## 当前限制

- 实例状态尚未持久化恢复。
- 调度器是单进程实现，尚未使用 MQ 或分布式 Worker。
- PDF 文本解析和带引用搜索仍需专用适配器。
- 外部课程平台提交仍需登录态、提交 Adapter 和人工确认。
