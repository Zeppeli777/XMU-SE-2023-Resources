# IoC / DIP / DI 演示项目

## 一、项目简介

- **课程信息**：厦门大学 / 体系结构 / Homework 8 / 2026年5月5日
- **项目目标**：通过 Java 21 + Spring Boot 6 实际可运行的代码示例，演示 IoC（控制反转）、DIP（依赖倒置原则）、DI（依赖注入）三大核心概念
- **技术栈**：
  - Java 21（使用 `sealed class`、`record`、`var`、`pattern matching` 等新特性）
  - Spring Boot 3.4.x（Spring Framework 6.x）
  - Maven 3.9+
  - JUnit 5 + Spring Boot Test
  - SLF4J + Logback

## 二、前置要求

- JDK 21 或更高版本
- Maven 3.9 或更高版本

## 三、项目结构

```
ioc-dip-di-demo/
├── pom.xml                          # Maven 配置，Java 21，Spring Boot 3.x
├── README.md                        # 本文件
├── REPORT.md                        # 作业报告（含截图占位）
├── screenshots/                     # 截图目录（放入运行截图）
└── src/
    ├── main/java/com/example/demo/
    │   ├── DemoApplication.java      # Spring Boot 启动类
    │   ├── config/                   # @Configuration 配置类
    │   │   └── AppConfig.java
    │   ├── ioc/                      # IoC 演示包
    │   │   ├── MessageService.java
    │   │   ├── ConsoleMessageService.java
    │   │   ├── TraditionalWay.java
    │   │   ├── IocWay.java
    │   │   └── IocComparisonDemo.java
    │   ├── dip/                      # DIP 演示包
    │   │   ├── abstraction/          #   抽象层
    │   │   │   ├── MessageSender.java
    │   │   │   └── NotificationService.java
    │   │   ├── bad/                  #   反面示例
    │   │   │   └── TightCoupledNotification.java
    │   │   ├── good/                 #   正面示例
    │   │   │   ├── EmailSender.java
    │   │   │   ├── SmsSender.java
    │   │   │   └── DecoupledNotification.java
    │   │   └── DipComparisonDemo.java
    │   └── di/                       # DI 演示包
    │       ├── PaymentProcessor.java
    │       ├── CreditCardProcessor.java
    │       ├── PayPalProcessor.java
    │       ├── ConstructorInjection.java
    │       ├── SetterInjection.java
    │       ├── FieldInjection.java
    │       └── DiComparisonDemo.java
    └── test/java/com/example/demo/
        ├── IocTest.java
        ├── DipTest.java
        └── DiTest.java
```

## 四、核心概念速览

| 概念 | 一句话定义 |
|------|-----------|
| **IoC**（控制反转） | 将对象的创建和管理权从程序代码反转到外部容器/框架 |
| **DIP**（依赖倒置原则） | 高层模块不应依赖低层模块，二者都应依赖抽象 |
| **DI**（依赖注入） | IoC 的一种实现方式，由容器将依赖注入对象（构造器/Setter/字段） |

## 五、快速启动

```bash
# 1. 进入项目目录
cd ioc-dip-di-demo

# 2. 编译并安装
mvn clean install

# 3. 运行（Spring Boot 启动后自动运行所有演示）
mvn spring-boot:run

# 4. 或直接运行 DemoApplication 的 main 方法
```

> **Windows PowerShell 用户注意**：PowerShell 默认编码为 GBK，中文输出会乱码。
> 项目根目录提供了 `run.ps1` 脚本，会自动设置编码后启动：
> ```powershell
> .\run.ps1          # 运行项目
> .\run.ps1 test     # 运行测试
> ```
> 也可在 Git Bash / WSL / IDE 内置终端中运行，通常无需额外配置。

## 六、运行测试

```bash
mvn test
```

测试覆盖：
- **IocTest**：验证传统方式与 Spring 容器方式的 Bean 管理
- **DipTest**：验证违反 DIP / 遵循 DIP 两种设计，以及接口多态
- **DiTest**：验证构造器注入 / Setter 注入 / 字段注入的正确性

## 七、模块说明

- **ioc/**：对比传统 `new` 方式与 Spring IoC 容器管理方式，展示控制反转
- **dip/**：
  - `bad/` — 高层直接 `new` 低层具体类，违反 DIP
  - `good/` — 高层依赖抽象接口，低层实现接口，遵循 DIP
- **di/**：展示构造器注入、Setter 注入、字段注入三种 DI 方式
- **config/**：Java Config 集中定义 Bean（`@Configuration` + `@Bean`）
