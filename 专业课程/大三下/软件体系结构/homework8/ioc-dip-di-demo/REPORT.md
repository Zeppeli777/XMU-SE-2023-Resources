# Homework 8 报告 —— IoC、DIP、Dependency Injection

> 课程：体系结构 | 学号：XXX | 姓名：XXX | 日期：2026年5月5日

---

## 一、IoC（控制反转）

### 1.1 概念解释

IoC（Inversion of Control，控制反转）是一种设计思想：将对象的创建、组装和生命周期管理权从应用程序代码中"反转"给外部容器/框架。在传统编程模式中，调用方通过 `new` 关键字主动创建依赖对象，控制权掌握在程序代码手中；而在 IoC 模式下，程序声明自己"需要什么"，由容器负责创建并注入，控制权从代码反转到容器。

本项目通过 `TraditionalWay`（传统 `new` 方式）与 `IocWay`（Spring 容器管理方式）的对比展示 IoC 的优势：传统方式中 `TraditionalWay` 直接 `new ConsoleMessageService()`，与具体实现强耦合；IoC 方式中 `IocWay` 仅声明需要 `MessageService` 接口，Spring 容器自动将 `@Component` 标注的 `ConsoleMessageService` 注入，调用方无需知道具体实现类的存在。当需要替换实现时，传统方式必须修改源代码，而 IoC 方式只需调整容器配置，符合"对修改关闭"原则。

### 1.2 核心代码

```java
// 传统方式 —— 程序自己 new 依赖（强耦合）
public class TraditionalWay {
    private final MessageService service;
    public TraditionalWay() {
        this.service = new ConsoleMessageService(); // 直接 new 具体类
    }
}

// IoC 方式 —— 容器注入依赖（松耦合）
@Component
public class IocWay {
    private final MessageService service;
    public IocWay(MessageService service) {  // 容器自动注入
        this.service = service;
    }
}
```

### 1.3 运行结果

<!-- 截图占位：IoC对比运行结果 -->
![IoC运行截图](screenshots/ioc-run.png)

---

## 二、DIP（依赖倒置原则）

### 2.1 概念解释

DIP（Dependency Inversion Principle，依赖倒置原则）是 SOLID 原则中的"D"，包含两条核心规则：
1. 高层模块不应该依赖低层模块，二者都应该依赖抽象
2. 抽象不应该依赖细节，细节应该依赖抽象

其本质是"面向接口编程"——通过在高层与低层之间引入抽象层（接口/抽象类），切断直接的编译期依赖。这样低层实现可以自由替换，高层无需任何修改。

本项目中的抽象层设计：`MessageSender` 接口定义发送消息的契约，`NotificationService` 抽象类（高层模块）依赖 `MessageSender` 而非具体实现。`EmailSender` 和 `SmsSender`（低层模块）实现 `MessageSender` 接口。UML 类图思路：高层 NotificationService → 依赖 → MessageSender（抽象） ← 实现 ← EmailSender / SmsSender（低层），依赖方向从"高层→低层"扭转为"高层→抽象←低层"。

### 2.2 核心代码

```java
// 违反 DIP —— 高层直接依赖低层具体类
public class TightCoupledNotification {
    private final BadEmailSender emailSender;  // 依赖具体类
    public TightCoupledNotification() {
        this.emailSender = new BadEmailSender();
    }
}

// 遵循 DIP —— 高层依赖抽象，低层实现抽象
public class DecoupledNotification extends NotificationService {
    public DecoupledNotification(MessageSender sender) {  // 依赖抽象
        super(sender);
    }
}
// 低层实现
public class EmailSender implements MessageSender { ... }
public class SmsSender implements MessageSender { ... }
```

### 2.3 运行结果

<!-- 截图占位：DIP对比运行结果 -->
![DIP运行截图](screenshots/dip-run.png)

---

## 三、Dependency Injection（依赖注入）

### 3.1 概念解释

DI（Dependency Injection，依赖注入）是 IoC 的一种具体实现方式，将对象所需的依赖在运行时由外部容器"注入"进来，而非对象自身创建。三种注入方式及其适用场景：

1. **构造器注入（Constructor Injection）**：通过构造器参数传入依赖，推荐方式。依赖声明为 `final` 字段，对象创建后不可变，必填依赖一目了然。适用于所有必需依赖。

2. **Setter 注入（Setter Injection）**：通过 setter 方法注入依赖，对象可在创建后重新配置。适用于可选依赖或有合理默认值的依赖。缺点是依赖可能处于未注入状态。

3. **字段注入（Field Injection）**：通过 `@Autowired` 直接注入字段，代码最简洁。缺点明显：隐藏了依赖关系（查看类定义无法知道它依赖什么），难以在不启动 Spring 容器的情况下进行单元测试，字段不能是 `final`。

### 3.2 核心代码

```java
// 构造器注入 —— final 字段，不可变
@Component
public class ConstructorInjection {
    private final PaymentProcessor creditCard;
    public ConstructorInjection(PaymentProcessor creditCard,
                                @Qualifier("payPalProcessor") PaymentProcessor payPal) {
        this.creditCard = creditCard;
    }
}

// Setter 注入 —— 可选依赖，可替换
@Component
public class SetterInjection {
    private PaymentProcessor processor;
    @Autowired
    @Qualifier("payPalProcessor")
    public void setPaymentProcessor(PaymentProcessor processor) {
        this.processor = processor;
    }
}

// 字段注入 —— 最简洁
@Component
public class FieldInjection {
    @Autowired
    private PaymentProcessor creditCardProcessor;
}
```

### 3.3 运行结果

<!-- 截图占位：三种注入方式运行结果 -->
![DI运行截图](screenshots/di-run.png)

---

## 四、总结

IoC、DIP 和 DI 三者是递进与互补的关系：

**IoC（控制反转）** 是宏观层面的设计思想，回答的是"谁掌控对象的创建和管理"——将控制权从程序代码反转到外部容器，使程序从"主动创建"变为"被动接收"。它不指定具体实现手段。

**DIP（依赖倒置原则）** 是面向对象设计层面的指导原则，回答的是"模块之间应该如何依赖"——通过引入抽象层，让高层和低层都依赖抽象而非具体，实现编译期解耦。DIP 是设计层面的约束，不规定如何满足这个约束。

**DI（依赖注入）** 是 IoC 的一种具体实现技术，回答的是"依赖怎么到达调用方"——通过构造器、Setter 或字段将依赖注入对象。DI 是最常用也最成熟的 IoC 实现方式，Spring Framework 的核心就是 DI 容器。

三者关系可概括为：**IoC 是思想，DIP 是设计原则，DI 是实现手段**。一个优秀的软件架构通常三者并用：以 IoC 容器（如 Spring）管理对象生命周期，代码设计遵循 DIP（面向抽象编程），由容器通过 DI 将具体实现注入。三者结合使系统具备低耦合、高内聚、易测试、易扩展的特征。

---

## 附录：完整源码索引

- `src/main/java/com/example/demo/DemoApplication.java` — Spring Boot 启动类
- `src/main/java/com/example/demo/config/AppConfig.java` — Java Config 配置
- `src/main/java/com/example/demo/ioc/MessageService.java` — IoC 抽象接口
- `src/main/java/com/example/demo/ioc/ConsoleMessageService.java` — IoC 托管实现
- `src/main/java/com/example/demo/ioc/TraditionalWay.java` — IoC 传统方式
- `src/main/java/com/example/demo/ioc/IocWay.java` — IoC 容器方式
- `src/main/java/com/example/demo/ioc/IocComparisonDemo.java` — IoC 对比入口
- `src/main/java/com/example/demo/dip/abstraction/MessageSender.java` — DIP 抽象发送器
- `src/main/java/com/example/demo/dip/abstraction/NotificationService.java` — DIP 高层抽象
- `src/main/java/com/example/demo/dip/bad/TightCoupledNotification.java` — DIP 反面示例
- `src/main/java/com/example/demo/dip/good/EmailSender.java` — DIP 正面：邮件实现
- `src/main/java/com/example/demo/dip/good/SmsSender.java` — DIP 正面：短信实现
- `src/main/java/com/example/demo/dip/good/DecoupledNotification.java` — DIP 正面：解耦通知
- `src/main/java/com/example/demo/dip/DipComparisonDemo.java` — DIP 对比入口
- `src/main/java/com/example/demo/di/PaymentProcessor.java` — DI sealed interface
- `src/main/java/com/example/demo/di/CreditCardProcessor.java` — DI 信用卡实现
- `src/main/java/com/example/demo/di/PayPalProcessor.java` — DI PayPal 实现
- `src/main/java/com/example/demo/di/ConstructorInjection.java` — DI 构造器注入
- `src/main/java/com/example/demo/di/SetterInjection.java` — DI Setter 注入
- `src/main/java/com/example/demo/di/FieldInjection.java` — DI 字段注入
- `src/main/java/com/example/demo/di/DiComparisonDemo.java` — DI 对比入口
- `src/test/java/com/example/demo/IocTest.java` — IoC 单元测试
- `src/test/java/com/example/demo/DipTest.java` — DIP 单元测试
- `src/test/java/com/example/demo/DiTest.java` — DI 单元测试

## 附录：测试运行截图

<!-- 截图占位：mvn test 测试结果 -->
![单元测试截图](screenshots/test-results.png)
