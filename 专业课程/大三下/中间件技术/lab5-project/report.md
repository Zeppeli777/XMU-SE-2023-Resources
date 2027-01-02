# 实验五：基于 Go 的服务注册与发现中间件

## 实验目的

- 理解服务注册、租约与发现机制
- 将实验一中的心跳检测发展为注册中心中的租约续期
- 为后续编排实验提供可发现的服务基础设施

## 与前序实验的关系

- 继承实验一的心跳/故障检测思想
- 延续实验二中的自定义 TCP 文本协议
- 沿用实验四的独立服务封装方式

## 总体设计

```mermaid
flowchart LR
    NodeA[Service Node A] -->|REGISTER / HEARTBEAT| Registry[Registry Server]
    NodeB[Service Node B] -->|REGISTER / HEARTBEAT| Registry
    Client[Discovery Client] -->|DISCOVER| Registry
    Registry --> Page[HTTP Status Page]
```

图 5-1 展示了实验五的总体结构。服务节点首先向注册中心执行注册，随后通过心跳维持租约；客户端则按服务名执行发现操作，注册中心同时提供状态页和接口用于观察当前注册表状态。

## 协议与租约设计

| 命令 | 说明 |
| --- | --- |
| `REGISTER service host port [meta_json]` | 注册服务实例 |
| `HEARTBEAT instance_id` | 续租 |
| `DISCOVER service` | 获取在线实例 |
| `DEREGISTER instance_id` | 注销实例 |
| `LIST` | 查看所有服务 |

这一组命令体现了注册发现中间件的最小核心能力：服务加入、租约续期、服务发现与服务退出。

## 核心实现

- 注册中心维护 `service -> instances`
- 每个实例带 `leaseDeadline`
- 后台巡检线程清理过期实例
- 通过模拟节点程序演示注册、续租和失效摘除

### 运行与交互截图

图 5-2 为注册中心启动截图。可以看到服务同时开放了 TCP 端口 `9200` 和 HTTP 状态页端口 `19200`。

![实验五注册中心启动](/C:/Users/86158/Desktop/中间件/lab5-project/assets/lab5-registry-start.png)

图 5-3 为模拟服务节点截图。该节点启动后自动向注册中心注册，并获得唯一实例 ID。

![实验五服务注册](/C:/Users/86158/Desktop/中间件/lab5-project/assets/lab5-service-register.png)

图 5-4 为客户端发现结果截图。可以看到客户端按照服务名 `kv-store` 查询到了在线实例及其地址、元数据和租约信息。

![实验五发现结果](/C:/Users/86158/Desktop/中间件/lab5-project/assets/lab5-discover-result.png)

图 5-5 为状态页截图。页面不仅展示当前在线服务实例，还展示了最近持续收到的 `HEARTBEAT` 命令，这很好地体现了租约续期机制。

![实验五状态页](/C:/Users/86158/Desktop/中间件/lab5-project/assets/lab5-status-page.png)

图 5-6 为 `/api/status` 返回结果截图。该接口提供了适合程序读取的注册表快照和最近命令记录，为后续实验六的工作流调用提供了基础。

![实验五状态接口](/C:/Users/86158/Desktop/中间件/lab5-project/assets/lab5-status-api.png)

## 测试与结果

- 覆盖注册成功与多实例发现
- 覆盖心跳续租
- 覆盖超时摘除
- 覆盖注销
- 覆盖非法命令和重复注册场景

从测试结果和页面观测都可以看出，实验五已经具备一个小型注册发现中间件的完整轮廓。它不仅能保存服务实例，还能通过心跳维持租约、通过发现接口返回在线实例，并通过状态页和接口暴露运行态信息。

## 问题与反思

- 服务发现本质上也是一类状态型中间件
- 文本协议便于演示，但真实系统更适合结构化协议
- 租约机制能有效解决实例异常退出时的清理问题

进一步看，实验五与实验一的最大关联在于：实验一中的 watchdog 更偏“检测节点是否存活”，而实验五中的注册中心则把这种检测能力扩展成了“可供其他服务查询和使用的共享状态”。这也是中间件能力逐步平台化的一种体现。
