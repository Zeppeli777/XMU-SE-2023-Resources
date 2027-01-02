# 双向适配器模式（Bidirectional Adapter Pattern）

> 厦门大学软件体系结构课程 — Homework 7

## 项目介绍

本项目以**国际旅行电源插座转换**为生活化场景，演示了**双向适配器模式**（Bidirectional Adapter Pattern）的完整实现。

当你在欧洲买了一个圆头插头的吹风机，带到美国却只找到扁头插座时——你需要一个**双向适配器**。它一边是圆头接口（适配欧标），一边是扁头接口（适配美标），能够双向透明转换。

### 核心概念

双向适配器同时实现两个不兼容的接口，在两个接口之间进行双向转换，使得：

- 欧标设备可以通过适配器接入美标插座（圆头 → 扁头）
- 美标设备可以通过适配器接入欧标插座（扁头 → 圆头）

## 技术栈

| 技术 | 版本 |
|------|------|
| Java | 21+ |
| Maven | 3.8+ |
| 构建工具 | Maven exec-maven-plugin |

## 项目结构

```
homework7/
├── pom.xml                          # Maven 项目配置
├── README.md                        # 项目说明文档
├── report.md                         # 课程报告
└── src/main/java/com/xmu/architecture/adapter/
    ├── EuropeanSocket.java          # 欧标插座接口（圆头）
    ├── USSocket.java                # 美标插座接口（扁头）
    ├── EuropeanDevice.java          # 欧洲电器设备实现
    ├── USDevice.java                # 美国电器设备实现
    ├── BidirectionalSocketAdapter.java  # 双向适配器（核心）
    └── Main.java                    # 演示程序入口
```

## 环境要求

- **JDK 21** 或更高版本
- **Maven 3.8** 或更高版本
- 操作系统：Windows / macOS / Linux 均可

验证环境：

```bash
java --version   # 应显示 21 或更高
mvn --version    # 应显示 3.8 或更高
```

## 启动方式

### 1. 编译项目

```bash
mvn compile
```

### 2. 运行演示程序

```bash
mvn exec:java
```

### 3. 一键编译并运行

```bash
mvn compile exec:java
```

## 运行示例

```
╔══════════════════════════════════════════════════════╗
║    双向适配器模式演示 — 国际旅行电源插座转换       ║
║    Bidirectional Adapter Pattern Demo                ║
╚══════════════════════════════════════════════════════╝

──────────────────────────────────────────────────────────

📌 场景一：欧标设备 → 美标插座（圆头转扁头）
  旅行场景：你在德国买了一台吹风机，带到美国酒店使用

1. 设备信息: 博朗吹风机（德国购买）
   插头类型: 欧标 Type-C（圆头两脚）
   额定电压: 220V

2. 连接状态: 欧标设备 → 适配器 → 美标插座 (220V → 110V)

3. 插入美标插座:
   [适配器] 物理转换：圆头→扁头（机械结构适配）
   [适配器] 电压转换：220V→110V（内置降压变压器）
   [适配器] 已为美标插座提供扁头接口
     └─ 下游设备: [博朗吹风机（德国购买）] 使用圆形插针（Φ4.0mm）接入电源 ✓

...

✅ 所有演示场景执行完毕。
```

## 设计模式类图

```
┌─────────────────┐         ┌─────────────────┐
│ EuropeanSocket  │         │    USSocket     │
│ (接口·圆头)     │         │  (接口·扁头)    │
├─────────────────┤         ├─────────────────┤
│+connectWith     │         │+connectWith     │
│ RoundPins()     │         │ FlatPins()      │
│+getVoltage()    │         │+getVoltage()    │
│+getSocketType() │         │+getSocketType() │
└────────┬────────┘         └────────┬────────┘
         │                           │
         │  implements               │  implements
         │                           │
┌────────┴───────────────────────────┴────────┐
│         BidirectionalSocketAdapter          │
│              (双向适配器)                    │
├─────────────────────────────────────────────┤
│- usDevice: USSocket                        │
│- euDevice: EuropeanSocket                  │
│- currentDirection: Direction               │
├─────────────────────────────────────────────┤
│+connectUSDevice(USSocket)                   │
│+connectEUDevice(EuropeanSocket)             │
│+connectWithRoundPins(): String  (欧标侧)    │
│+connectWithFlatPins(): String   (美标侧)    │
│+selfCheck(): String                         │
│+getConnectedDeviceInfo(): String            │
└─────────────────────────────────────────────┘
```
