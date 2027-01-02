# Homework 8 —— IoC / DIP / DI 演示项目

> 用途：将本文档完整复制，粘贴给已接入 DeepSeek V4 Pro 的 Claude Code，作为项目生成指令。

---

## 一、作业目标

创建一个 Java 21+ 的 Maven/Gradle 项目，通过**实际可运行的代码示例**演示以下三个核心概念：

1. **IoC（Inversion of Control，控制反转）**
2. **DIP（Dependency Inversion Principle，依赖倒置原则）**
3. **Dependency Injection（依赖注入，DI）**

项目需包含完整的源码、函数级注释、运行截图占位，以及两份 Markdown 文档。

---

## 二、技术要求

| 项 | 要求 |
|---|---|
| 语言 | Java 21 或更高版本（使用新特性如 `record`、`sealed class`、`var`、`pattern matching` 等） |
| 构建工具 | Maven（推荐）或 Gradle |
| 依赖管理 | 引入 **Spring Framework** 或 **Spring Boot** 来演示框架级 IoC/DI |
| 纯 Java 演示 | 必须同时包含**不依赖 Spring 的纯 Java 实现**（手动依赖注入 / Service Locator / Factory 模式等） |
| 测试 | 使用 JUnit 5 编写单元测试，验证注入是否正确 |
| 日志 | 使用 SLF4J + Logback 或 Java 内置日志 |

---

## 三、概念讲解与代码实现要求

### 3.1 IoC（控制反转）

- **文字说明**：清晰解释 IoC 的含义——将对象的创建和管理权从程序代码反转给外部容器/框架。
- **代码演示**：
  - **传统方式**：程序自己 `new` 依赖对象。
  - **IoC 方式**：由 Spring 容器管理 Bean 的生命周期，通过配置文件或注解获取对象。
  - 两个版本对比运行，输出结果一致，展示 IoC 带来的松耦合优势。

### 3.2 DIP（依赖倒置原则）

- **文字说明**：
  - 高层模块不应该依赖低层模块，二者都应该依赖抽象。
  - 抽象不应该依赖细节，细节应该依赖抽象。
- **代码演示**：
  - **违反 DIP 的反面示例**：高层类直接 `new` 低层具体类。
  - **遵循 DIP 的正向示例**：高层类依赖接口/抽象类，低层类实现接口，通过构造器注入。
  - 使用 `interface` 或 `abstract class` 定义抽象层。

### 3.3 Dependency Injection（依赖注入）

- **文字说明**：DI 是 IoC 的一种实现方式，解释三种注入方式的概念。
- **代码演示**（必须全部包含）：
  1. **构造器注入（Constructor Injection）** —— 推荐方式，必填依赖
  2. **Setter 注入（Setter Injection）** —— 可选依赖
  3. **字段注入（Field Injection）** —— `@Autowired` 直接注字段
- 三种方式各写一个完整的 Spring Bean 示例，展示如何注入同一接口的不同实现。

---

## 四、项目结构（强制）

```
ioc-dip-di-demo/
├── pom.xml                                 # Maven 配置，Java 21，Spring Boot 3.x
├── README.md                               # 项目介绍 + 启动说明（见下文第6节）
├── REPORT.md                               # 作业报告文档（见下文第6节）
└── src/
    ├── main/
    │   ├── java/com/example/demo/
    │   │   ├── DemoApplication.java        # Spring Boot 启动类
    │   │   │
    │   │   ├── ioc/                        # IoC 演示包
    │   │   │   ├── TraditionalWay.java     # 传统方式：手动 new
    │   │   │   ├── IocWay.java            # IoC 方式：Spring 容器管理
    │   │   │   └── IocComparisonDemo.java  # 对比运行入口
    │   │   │
    │   │   ├── dip/                        # DIP 演示包
    │   │   │   ├── abstraction/            # 抽象层（接口）
    │   │   │   │   ├── MessageSender.java
    │   │   │   │   └── NotificationService.java
    │   │   │   ├── bad/                    # 反面示例（违反DIP）
    │   │   │   │   └── TightCoupledNotification.java
    │   │   │   ├── good/                   # 正面示例（遵循DIP）
    │   │   │   │   ├── EmailSender.java
    │   │   │   │   ├── SmsSender.java
    │   │   │   │   └── DecoupledNotification.java
    │   │   │   └── DipComparisonDemo.java  # 对比运行入口
    │   │   │
    │   │   ├── di/                         # DI 演示包
    │   │   │   ├── ConstructorInjection.java
    │   │   │   ├── SetterInjection.java
    │   │   │   ├── FieldInjection.java
    │   │   │   ├── PaymentProcessor.java   # 被注入的接口
    │   │   │   ├── CreditCardProcessor.java
    │   │   │   ├── PayPalProcessor.java
    │   │   │   └── DiComparisonDemo.java   # 三种注入方式运行入口
    │   │   │
    │   │   └── config/
    │   │       └── AppConfig.java          # Java Config 配置类（@Configuration, @Bean）
    │   │
    │   └── resources/
    │       └── application.properties      # Spring 配置文件（可为空）
    │
    └── test/
        └── java/com/example/demo/
            ├── IocTest.java               # IoC 单元测试
            ├── DipTest.java               # DIP 单元测试
            └── DiTest.java                # DI 单元测试（三种注入方式各一个测试）
```

---

## 五、代码规范（强制遵守）

1. **函数级注释**：每个 `public` / `protected` 方法必须有 Javadoc，包含：
   - 方法功能简述
   - `@param` 参数说明
   - `@return` 返回值说明（如有）
   - `@throws` 异常说明（如有）
2. **类级注释**：每个类必须有 Javadoc，说明该类的职责和所属概念（IoC/DIP/DI）。
3. **关键行内注释**：复杂逻辑或设计意图处添加行内注释 `//`。
4. **包级注释**：每个包创建 `package-info.java`，说明该包对应的概念和包含内容。
5. **命名规范**：
   - 类名：UpperCamelCase
   - 方法名 / 变量名：lowerCamelCase
   - 常量：UPPER_SNAKE_CASE
   - 包名：全小写
6. **代码格式化**：合理使用空行分隔逻辑块，避免过度嵌套。
7. **记录日志**：关键操作使用 `logger.info()` / `logger.debug()` 记录，便于运行截图展示输出。

---

## 六、文档要求（必须生成）

### 6.1 README.md —— 项目介绍与启动指南

包含以下章节：

```markdown
# IoC / DIP / DI 演示项目

## 一、项目简介
- 课程信息（厦门大学 / Homework 8 / 2026年5月5日）
- 项目目标：通过 Java 21 + Spring Boot 演示 IoC、DIP、DI 三大核心概念
- 技术栈清单

## 二、前置要求
- JDK 21+
- Maven 3.9+

## 三、项目结构
- 树状目录说明

## 四、核心概念速览
- IoC、DIP、DI 一句话定义

## 五、快速启动
1. 克隆/解压项目
2. mvn clean install
3. mvn spring-boot:run
4. 或运行各 Demo 的 main 方法

## 六、运行测试
- mvn test

## 七、模块说明
- ioc/ 包：...
- dip/ 包：...
- di/ 包：...
```

### 6.2 REPORT.md —— 作业报告文档（含截图占位）

包含以下章节（**截图位置用注释标记**）：

```markdown
# Homework 8 报告 —— IoC、DIP、Dependency Injection

> 课程：XXX | 学号：XXX | 姓名：XXX | 日期：2026年5月5日

---

## 一、IoC（控制反转）

### 1.1 概念解释
（200字以上，结合代码示例说明）

### 1.2 核心代码
```java
（关键代码片段）
```

### 1.3 运行结果
<!-- 截图占位：IoC对比运行结果 -->
![IoC运行截图](screenshots/ioc-run.png)

---

## 二、DIP（依赖倒置原则）

### 2.1 概念解释
（200字以上，结合 UML 类图思路说明抽象层设计）

### 2.2 核心代码
（包含违反DIP和遵循DIP两种代码对比）

### 2.3 运行结果
<!-- 截图占位：DIP对比运行结果 -->
![DIP运行截图](screenshots/dip-run.png)

---

## 三、Dependency Injection（依赖注入）

### 3.1 概念解释
（200字以上，说明三种注入方式的区别与适用场景）

### 3.2 核心代码
（Constructor / Setter / Field 三种注入完整代码）

### 3.3 运行结果
<!-- 截图占位：三种注入方式运行结果 -->
![DI运行截图](screenshots/di-run.png)

---

## 四、总结
（对比 IoC / DIP / DI 三者关系，总结各自作用与联系，300字以上）

---

## 附录：完整源码索引
- （列出所有源文件路径）

## 附录：测试运行截图
<!-- 截图占位：mvn test 测试结果 -->
![单元测试截图](screenshots/test-results.png)
```

---

## 七、额外要求

1. 所有代码必须**真实可编译运行**，不能写伪代码。
2. Spring Boot 启动后应自动运行各 Demo，控制台输出清晰的概念演示日志。
3. 每个 Demo 的 `main` 方法或 `@PostConstruct` 方法打印分隔线，如：
   ```
   ============ IoC 演示开始 ============
   ============ IoC 演示结束 ============
   ```
4. 预留 `screenshots/` 目录（空的即可），方便用户放入运行截图。
5. 使用 UTF-8 编码，中文输出不乱码。

---

## 八、验证清单（生成完成后自检）

- [ ] `pom.xml` 指定 Java 21，Spring Boot 3.x
- [ ] 所有 `public` 方法有 Javadoc
- [ ] 三个概念各有**独立包**和**独立 Demo 入口**
- [ ] DIP 模块包含 `bad/`（反面）和 `good/`（正面）子包
- [ ] DI 模块包含三种注入方式（Constructor / Setter / Field）
- [ ] JUnit 5 测试全部通过
- [ ] README.md 包含完整启动说明
- [ ] REPORT.md 包含所有截图占位
- [ ] `mvn clean test` 编译测试通过无报错
