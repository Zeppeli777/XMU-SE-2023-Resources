# 双向适配器模式课程报告

> **课程名称**：软件体系结构 — Homework 7
> **题目**：什么是双向适配器？请举例说明实现方式
> **姓名**：（请填写）
> **学号**：（请填写）
> **日期**：2026-05-05

---

## 一、双向适配器概念解释

### 1.1 适配器模式回顾

适配器模式（Adapter Pattern）是 GoF 23 种经典设计模式中的一种**结构型模式**，其核心思想是将一个类的接口转换成客户端期望的另一个接口，使原本由于接口不兼容而无法一起工作的类能够协同工作。

### 1.2 双向适配器的定义

**双向适配器**（Bidirectional Adapter）是适配器模式的一种扩展形态。与传统的单向适配器不同，双向适配器**同时实现两个不兼容的接口**，能够在两个接口之间进行**双向透明转换**。

```text
传统单向适配器：    Client ──▶ Target(接口) ◀── Adapter ◀── Adaptee
                     （只能将 Adaptee 适配为 Target，方向固定）

双向适配器：        ClientA ◀─▶ Adapter ◀─▶ ClientB
                     （适配器同时实现 InterfaceA 和 InterfaceB，双向互通）
```

### 1.3 核心特征

| 特征 | 说明 |
|------|------|
| **双重实现** | 同时实现两个目标接口 |
| **双向转换** | A→B 和 B→A 两个方向均可工作 |
| **对称设计** | 两侧接口地位平等，无主次之分 |
| **透明性** | 对调用方而言，适配器就是目标接口的普通实现 |

### 1.4 适用场景

- 两个系统需要互操作，且双方接口已经固定无法修改
- 需要在两个不同的抽象层级之间建立双向通信
- 新旧系统共存期间，需要双向兼容
- 不同厂商/标准之间的桥接（如本文的电源插座案例）

---

## 二、实现思路

### 2.1 场景选择

选择**国际旅行电源插座转换**作为生活化场景，原因如下：

1. **直观易懂**：大多数人有国际旅行经验或相关常识
2. **天然双向**：欧标↔美标的转换本身就是双向需求
3. **接口清晰**：两种插座标准差异明显（圆头 vs 扁头、220V vs 110V）

### 2.2 接口设计

定义两个互不兼容的电源插座接口：

```text
EuropeanSocket (欧标·圆头)          USSocket (美标·扁头)
├── connectWithRoundPins()    vs    ├── connectWithFlatPins()
├── getVoltage() → "220V"     vs    ├── getVoltage() → "110V"
└── getSocketType()           vs    └── getSocketType()
```

### 2.3 核心架构

```text
                    ┌──────────────────────────┐
                    │  BidirectionalSocket     │
                    │       Adapter            │
                    │                          │
   EuropeanDevice   │  - usDevice: USSocket    │    USSocket
   (欧标设备)       │  - euDevice: European..  │  调用方
       │            │                          │      │
       │  connect   │ 实现 EuropeanSocket:     │      │ connect
       ├───────────▶│   connectWithRoundPins() ├──────┤
       │  EUDevice  │   → 内部转调 US 设备     │      │
       │            │                          │      │
       │            │ 实现 USSocket:           │      │
       │            │   connectWithFlatPins()  │      │
       │            │   → 内部转调 EU 设备     │      │
       │            └──────────────────────────┘      │
       │                                              │
       │            ┌──────────────────────┐          │
       └───────────▶│ BidirectionalSocket  │◀─────────┘
                    │      Adapter         │
                    │ (另一个实例)          │
                    └──────────────────────┘
```

### 2.4 设计要点

1. **持有两侧引用**：适配器内部持有 `USSocket` 和 `EUDevice` 的引用，但同一时刻只有一个方向的设备连接
2. **方向枚举**：使用 `Direction` 枚举跟踪当前工作方向，便于状态查询
3. **Java 21 `var` 关键字**：局部变量使用 `var` 进行类型推断，体现现代 Java 特性
4. **自检能力**：提供 `selfCheck()` 方法，让适配器报告自身状态和能力

---

## 三、核心源码

### 3.1 接口定义

**EuropeanSocket.java** — 欧标插座接口（圆头）：

```java
public interface EuropeanSocket {
    String connectWithRoundPins();   // 使用圆形插针连接
    String getVoltage();             // 获取电压（220V）
    String getSocketType();          // 获取插座类型
}
```

**USSocket.java** — 美标插座接口（扁头）：

```java
public interface USSocket {
    String connectWithFlatPins();   // 使用扁平插针连接
    String getVoltage();            // 获取电压（110V）
    String getSocketType();         // 获取插座类型
}
```

### 3.2 设备实现

**EuropeanDevice.java** — 欧洲电器（如德国买的吹风机）：

```java
public class EuropeanDevice implements EuropeanSocket {
    private final String deviceName;

    @Override
    public String connectWithRoundPins() {
        return String.format("[%s] 使用圆形插针（Φ4.0mm）接入电源 ✓", deviceName);
    }

    @Override
    public String getVoltage() { return "220V"; }
}
```

### 3.3 双向适配器核心实现

**BidirectionalSocketAdapter.java** — 同时实现两个接口：

```java
public class BidirectionalSocketAdapter implements EuropeanSocket, USSocket {

    private USSocket usDevice;              // 被适配的美标设备
    private EuropeanSocket euDevice;        // 被适配的欧标设备
    private Direction currentDirection;     // 当前工作方向

    public enum Direction {
        EU_TO_US("欧标 → 美标"),
        US_TO_EU("美标 → 欧标");
    }

    // === 连接设备（设置适配方向）===
    public void connectUSDevice(USSocket device) {
        this.usDevice = device;
        this.euDevice = null;
        this.currentDirection = Direction.US_TO_EU;
    }

    public void connectEUDevice(EuropeanSocket device) {
        this.euDevice = device;
        this.usDevice = null;
        this.currentDirection = Direction.EU_TO_US;
    }

    // === 实现 EuropeanSocket：转换美标设备为欧标可用 ===
    @Override
    public String connectWithRoundPins() {
        if (usDevice == null) {
            return "[适配器] 错误：未连接任何美标设备";
        }
        var result = new StringBuilder();
        result.append("[适配器] 物理转换：扁头→圆头（机械结构适配）\n");
        result.append("[适配器] 电压转换：110V→220V（内置升压变压器）\n");
        result.append("[适配器] 已为欧标插座提供圆头接口\n");
        result.append("  └─ 下游设备: ").append(usDevice.connectWithFlatPins());
        return result.toString();
    }

    // === 实现 USSocket：转换欧标设备为美标可用 ===
    @Override
    public String connectWithFlatPins() {
        if (euDevice == null) {
            return "[适配器] 错误：未连接任何欧标设备";
        }
        var result = new StringBuilder();
        result.append("[适配器] 物理转换：圆头→扁头（机械结构适配）\n");
        result.append("[适配器] 电压转换：220V→110V（内置降压变压器）\n");
        result.append("[适配器] 已为美标插座提供扁头接口\n");
        result.append("  └─ 下游设备: ").append(euDevice.connectWithRoundPins());
        return result.toString();
    }

    // === 能力自检 ===
    public String selfCheck() {
        var sb = new StringBuilder();
        sb.append("========== 适配器自检 ==========\n");
        sb.append("适配器型号: BidirectionalSocketAdapter v1.0\n");
        sb.append("工作方向: ").append(currentDirection.getLabel()).append("\n");
        // ... 状态检查逻辑
        sb.append("支持转换: 欧标 ↔ 美标 双向\n");
        return sb.toString();
    }
}
```

### 3.4 演示程序

**Main.java** — 四个演示场景：

| 场景 | 描述 | 适配方向 |
|------|------|----------|
| 场景一 | 德产吹风机 → 美国酒店插座 | 欧标→美标（圆头转扁头） |
| 场景二 | 美版 MacBook → 德国酒店插座 | 美标→欧标（扁头转圆头） |
| 场景三 | 两个适配器同时工作 | 双向并行转换 |
| 场景四 | 适配器自检（空闲/连接/切换） | 能力自检 |

---

## 四、运行结果

### 4.1 编译运行

```bash
$ mvn compile exec:java
[INFO] BUILD SUCCESS
```

### 4.2 运行截图

> **（请在此处粘贴程序运行截图）**

![运行结果截图-场景一二](screenshots/demo-scenario-1-2.png)

![运行结果截图-场景三四](screenshots/demo-scenario-3-4.png)

### 4.3 预期输出摘要

```
╔══════════════════════════════════════════════════════╗
║    双向适配器模式演示 — 国际旅行电源插座转换       ║
╚══════════════════════════════════════════════════════╝

📌 场景一：欧标设备 → 美标插座（圆头转扁头）
   [适配器] 物理转换：圆头→扁头（机械结构适配）
   [适配器] 电压转换：220V→110V（内置降压变压器）
   └─ [博朗吹风机] 使用圆形插针（Φ4.0mm）接入电源 ✓

📌 场景二：美标设备 → 欧标插座（扁头转圆头）
   [适配器] 物理转换：扁头→圆头（机械结构适配）
   [适配器] 电压转换：110V→220V（内置升压变压器）
   └─ [MacBook Pro 充电器] 使用扁平插针接入电源 ✓

📌 场景三：双向同时工作（两路并行转换）
   适配器1: 欧标设备 → 美标插座 ✓
   适配器2: 美标设备 → 欧标插座 ✓

📌 场景四：适配器能力自检
   状态1（空闲）→ 状态2（欧标连接）→ 状态3（美标连接）✓

✅ 所有演示场景执行完毕。
```

---

## 五、总结

### 5.1 双向适配器的优势

1. **对称性**：两个方向地位平等，避免单向适配器"谁是主谁是客"的设计困扰
2. **代码复用**：一套适配器代码处理两个方向的转换逻辑，减少重复
3. **透明性**：调用方无需关心适配器的内部方向状态，按需调用对应接口即可
4. **灵活性**：同一个适配器实例可以根据需要随时切换连接方向

### 5.2 设计权衡

| 方面 | 评价 |
|------|------|
| 复杂度 | 比单向适配器略高，需维护方向状态 |
| 可维护性 | 良好，接口清晰分离 |
| 扩展性 | 易于增加新的插座标准（如英标 Type-G） |
| 实用性 | 适合接口对等、需要双向互通的场景 |

### 5.3 与相关模式的对比

- **单向适配器**：只有一个转换方向（Adaptee → Target），双向适配器是其对称扩展
- **桥接模式**：关注抽象与实现的分离，适配器关注接口转换
- **中介者模式**：协调多个对象的交互，适配器专注于一对一的接口转换
- **装饰器模式**：增强功能但不改变接口，适配器改变接口

### 5.4 实际应用场景

- **数据格式转换**：JSON ↔ XML 双向转换器
- **协议适配**：HTTP ↔ gRPC 双向网关
- **数据库驱动**：ODBC/JDBC 桥接，连接不同数据库
- **消息队列**：不同消息协议的相互转换（如 AMQP ↔ MQTT）
- **遗留系统集成**：新旧支付系统之间的双向订单转换

---

## 参考资料

1. Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). *Design Patterns: Elements of Reusable Object-Oriented Software.* Addison-Wesley.
2. Freeman, E., & Robson, E. (2004). *Head First Design Patterns.* O'Reilly Media.
3. Java Platform, Standard Edition 21 Documentation. Oracle.
