# 实验六：基于 Go 的轻量工作流编排与人工审批中间件

## 实验目的

- 理解编排中间件中的工作流定义、状态机与暂停恢复机制
- 将实验四与实验五整合进一个可执行的跨服务流程
- 展示“自动执行 + 人工审批”这一中间件式协作模式

## 与前序实验的关系

- 复用实验四中的 KV 服务作为状态操作目标
- 复用实验五中的注册发现作为服务定位手段
- 将前序实验能力提升为可编排的流程组件

## 总体设计

```mermaid
flowchart LR
    UI[Web Panel] --> API[Workflow API]
    API --> Engine[Workflow Engine]
    Engine --> Registry[Lab5 Registry]
    Engine --> KV[Lab4 KV Service]
    Engine --> Approval[Approval Store]
```

图 6-1 展示了实验六的总体结构。工作流服务通过注册中心发现实验四中的 KV 服务，再按预定义流程完成状态写入、校验、摘要生成和人工审批。

## 工作流说明

默认演示流程：

1. 从注册中心发现可用 KV 服务
2. 调用 KV 服务执行 `SET`
3. 调用 KV 服务执行 `GET` 校验
4. 生成人类可读摘要
5. 进入审批节点
6. 审批通过则完成，拒绝则失败

这条工作流很好地体现了中间件编排的特点：单个服务只完成局部功能，而编排层负责把发现、调用、校验和审批串联为完整流程。

## 核心实现

- 使用 YAML 描述工作流
- 使用内存状态机管理节点状态
- 审批节点进入 `waiting_approval`
- 审批接口驱动流程继续或失败
- 页面通过轮询展示实例和审批信息

### 运行与交互截图

图 6-2 至图 6-5 为实验六依赖服务的启动过程，分别对应实验四 KV 服务、实验五注册中心、实验五服务节点注册以及实验六工作流服务启动。

![实验六依赖-KV服务](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-kv-server-start.png)

![实验六依赖-注册中心](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-registry-start.png)

![实验六依赖-服务注册](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-svcnode-register.png)

![实验六工作流服务启动](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-workflow-server-start.png)

图 6-6 为工作流进入审批等待态的页面截图。可以看到一个工作流实例因为未发现服务而失败，另一个实例则成功完成发现、写入、校验和摘要生成，并在审批节点暂停。

![实验六等待审批](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-dashboard-waiting-approval.png)

图 6-7 为审批通过后的截图。此时工作流 `wf-2` 的所有节点都已经完成，整体状态切换为 `completed`。

![实验六审批通过](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-dashboard-approved-completed.png)

图 6-8 为审批拒绝后的截图。可以看到 `wf-3` 的前置任务已经完成，但在审批节点被拒绝后，工作流整体状态变为 `failed`。这体现了人工审批对流程结果的最终控制作用。

![实验六审批拒绝](/C:/Users/86158/Desktop/中间件/lab6-project/assets/lab6-dashboard-rejected-failed.png)

## 测试与结果

- 覆盖工作流成功完成
- 覆盖审批暂停与恢复
- 覆盖审批拒绝
- 覆盖发现不到 KV 服务时失败
- 覆盖 KV 校验失败时失败

从测试和截图结果都可以看出，实验六已经实现了一个完整的轻量工作流编排原型。它不仅能够执行跨服务调用，还能够在关键节点暂停并等待人工决策，最终根据审批结果将工作流标记为完成或失败。

## 问题与反思

- 编排层比单个服务更强调状态一致性和可观察性
- 审批节点虽然简单，但很好地体现了人机协同
- 若继续扩展，可增加重试、并行节点和持久化执行记录

实验六与前面几个实验最大的不同，在于它不再只关注某一个中间件能力本身，而是开始关注“如何把多个能力组织成一个完整流程”。从课程角度看，这一步也最接近大作业的思路：不是单点实现，而是编排、协作和状态流转。
