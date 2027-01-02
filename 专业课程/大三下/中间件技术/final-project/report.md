# 多 Agent 作业编排中间件项目说明

## 项目定位

项目实现的是一个面向课程作业自动化的领域中间件。它位于课程任务与模型、文件、工具、存储服务之间，统一处理工作流调度、状态推进、Agent 协作、人工审批和工件管理，而不是只完成某一道作业。

## 为什么是中间件

1. 对上提供统一任务、状态、审批和报告 API。
2. 对下适配 Kimi、工作区文件、DOCX、TCP KV 和注册中心。
3. 核心逻辑是协调、解耦、状态控制和服务复用。
4. 模型、工具、作业来源和存储后端均可替换。
5. 同一运行时可复用于编程、实验和调研类作业。

## 架构

```text
Dashboard -> REST API -> Workflow Engine -> ReAct/Tool Registry
                                         -> LLM / FS / DOCX / Registry / KV
```

默认流程：

```text
获取 -> 分析 -> 风格 -> 规划 -> 调研 -> 执行
-> 报告 -> 审核 -> 修订 -> 人工确认 -> 归档
```

## 使用的中间件

- 项目自身实现：工作流引擎、状态机、Tool Registry、Approval Gateway、Context/Artifact 协议。
- 可选接入：Lab4 TCP KV、Lab5 注册中心与服务发现。
- 通信机制：HTTP/REST。
- 非中间件依赖：Kimi 是模型服务，ReactFlow 是前端库，OOXML 是文档组件。

## 验证

- 后端 `go test ./...` 通过。
- Dashboard 7 个测试与生产构建通过。
- Kimi K2.5 真实生成 Go 源码、测试和 `go.mod`。
- 对生成代码运行 `go test ./...` 通过。
- 人工审批前暂停，批准后完成归档。

完整报告见 `deliverables/course-report.md` 和 `outputs/middleware-final-project-report.docx`。
