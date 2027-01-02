# 多 Agent 作业编排中间件架构

## 1. 架构定位

本项目采用领域中间件设计：它不直接绑定某一门课程或某一道题，而是把作业自动化所需的调度、上下文、工具、工件、质量控制和人工决策统一封装起来。

上层只需要提交作业来源、课程类型、技能偏好和工作区；下层可以替换 Kimi、其他 OpenAI-compatible 模型、本地文件工具、KV 服务、注册中心或未来的课程平台适配器。

## 2. 分层结构

```text
Presentation Layer
  React Dashboard / ReactFlow DAG / Approval Panel
                         |
Application-facing API
  Workflow / Report / Runtime / Filesystem / Approval REST API
                         |
Middleware Runtime
  Workflow Engine + State Machine + Context Bus + Approval Gateway
                         |
Agent Runtime
  ReAct Runner + Agent Role Protocol + Tool Registry + Quality Loop
                         |
Adapters and Services
  LLM Client / Workspace FS / OOXML Export / TCP KV / Registry Discovery
```

```mermaid
flowchart TB
    subgraph Presentation["表现层"]
        UI["Dashboard"]
        DAG["ReactFlow DAG"]
        AP["Approval Panel"]
    end

    subgraph API["应用接口层"]
        WA["Workflow API"]
        RA["Report API"]
        FA["Filesystem API"]
        RTA["Runtime API"]
    end

    subgraph Runtime["中间件运行时"]
        ENG["Workflow Engine"]
        STATE["State Machine"]
        CTX["Context Bus"]
        GATE["Approval Gateway"]
    end

    subgraph Agent["Agent 运行时"]
        REACT["ReAct Runner"]
        ROLE["Agent Role Protocol"]
        TOOL["Tool Registry"]
        QA["Review / Revision Loop"]
    end

    subgraph Adapter["适配器与服务"]
        MODEL["Kimi / LLM"]
        WORKSPACE["Workspace FS"]
        EXPORT["OOXML Export"]
        REGISTRY["Registry"]
        KV["TCP KV"]
    end

    Presentation --> API
    API --> Runtime
    Runtime --> Agent
    Agent --> Adapter
    REGISTRY -. discover .-> KV
```

### 中间件运行时

- `engine`：创建实例、推进节点、处理失败、暂停审批和恢复执行。
- `reactor`：统一执行 `Thought -> Action -> Observation -> Context Update`。
- `tools`：注册 Agent 能力，隔离工作流定义与具体实现。
- `runtimefs`：限制工作区访问范围，组织 workflow 工件。
- `server`：向上暴露稳定 REST API。

## 3. Agent 协作协议

Agent 不直接相互调用，而是通过共享 workflow context 和显式工件协作。这种方式类似中间件中的消息信封或黑板模式：上游写入结构化结果，下游按约定字段消费。

| 阶段 | 读取 | 写入 |
| --- | --- | --- |
| 需求分析 | 原始作业要求 | 类型、交付物、约束、验收标准 |
| 风格分析 | 工作区历史 Markdown/TXT | 常见标题、平均段落长度、来源文件 |
| 规划 | 作业要求、技能画像 | 执行计划 |
| 调研 | 要求、计划 | 背景材料、假设、待验证项 |
| 执行 | 要求、计划、调研 | 核心解答、实现文件 |
| 报告 | 所有上游产物、风格画像 | Markdown、DOCX |
| 审核 | 原始要求、报告、解答 | 状态和修改意见 |
| 修订 | 报告、审核意见 | 修订后的报告 |
| 归档 | 最终上下文 | 归档记录和更新后的风格画像 |

```mermaid
sequenceDiagram
    actor User as 用户
    participant API as Workflow API
    participant Engine as Workflow Engine
    participant Agents as Agent Runtime
    participant Tools as Tool Registry
    participant Artifacts as Artifact Store

    User->>API: 提交作业要求与工作区
    API->>Engine: 创建 workflow instance
    loop 每个自动节点
        Engine->>Agents: 调度 Agent 角色
        Agents->>Tools: Action(tool, context)
        Tools->>Artifacts: 写入结构化工件
        Tools-->>Agents: Observation
        Agents-->>Engine: 更新共享上下文
    end
    Engine-->>User: waiting_approval
    User->>API: approve / reject
    alt approve
        API->>Engine: 恢复并归档
    else reject
        API->>Engine: 标记 failed
    end
```

## 4. 状态机与人工网关

工作流状态：`running`、`waiting_approval`、`completed`、`failed`。

节点状态：`pending`、`running`、`waiting_approval`、`completed`、`failed`。

人工审批不是普通 UI 按钮，而是运行时网关：引擎保存上下文并停止调度；`approve` 后恢复剩余节点，`reject` 后将实例置为失败。外部提交、危险执行和最终归档应放在该边界之后。

```mermaid
stateDiagram-v2
    [*] --> running: submit
    running --> waiting_approval: approval node
    running --> failed: task error
    waiting_approval --> running: approve
    waiting_approval --> failed: reject
    running --> completed: all nodes done
    completed --> [*]
    failed --> [*]
```

## 5. 可插拔性

中间件通过以下稳定边界实现替换：

- `workflow.Node.Action`：工作流到 Agent 动作的协议。
- `tools.Registry`：动作到具体工具的协议。
- `llm.Config`：模型 Provider、Base URL 和 Model 的适配边界。
- workflow context：Agent 之间的数据交换协议。
- `.workflow-runtime/reports/{workflow-id}`：工件目录协议。
- REST API：Dashboard 或其他上层应用的调用边界。

## 6. 本项目使用的中间件技术

### 项目自身实现

- 工作流编排与状态机。
- Tool Registry 和 Adapter 模式。
- ReAct Agent 运行时。
- 人工审批网关。
- 上下文总线与工件协议。
- 降级策略和质量审核/修订回路。

### 外部或前序实验能力

- Lab4 TCP KV：可选键值存储服务。
- Lab5 Registry：可选服务注册与发现。
- HTTP/REST：前后端通信协议。

### 不应混淆为中间件

- Kimi K2.5 是模型服务，为 Agent 提供推理能力。
- ReactFlow 是前端 DAG 可视化库。
- OOXML 生成器是文档导出组件。
- 本地文件系统是工件存储基础设施。

项目即使不启用 TCP KV 和注册中心，仍然是中间件，因为它自身提供的核心产品就是通用编排、协调与适配能力；启用二者则进一步体现存储中间件和服务治理中间件的组合使用。

## 7. 安全与真实性约束

- 生成文件只能落到当前 workflow 的 `generated/` 目录。
- 拒绝绝对路径及 `..` 越界路径。
- Agent 不得把未执行的实验或测试描述为已完成。
- `llm`、`fallback`、`deterministic` 模式在 Dashboard 中显式展示。
- API Key 仅保存在被 Git 忽略的本地配置中，API 状态接口不返回明文密钥。

## 8. 后续演进

- 将内存状态持久化到数据库或事件存储。
- 使用消息队列实现异步 Agent 调度和重试。
- 使用 WebSocket/SSE 替代轮询。
- 接入带引用的搜索中间件和课程平台适配器。
- 为生成代码增加受控沙箱执行器和测试结果回写。
