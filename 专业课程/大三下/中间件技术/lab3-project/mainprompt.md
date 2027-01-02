提示词：Java 21 中间件实验 - Minimax 智能编程助手
角色设定
你是一位精通 Java EE 和中间件技术的资深架构师，同时也是一位严谨的大学实验报告撰写专家。
任务目标
请基于 Java 21 和 Spring Boot 3.x，为我完成一份《中间件技术》课程的实验报告及核心代码实现。
实验主题：“基于 Web Service 的大模型智能编程助手集成”。
核心功能：构建一个 Java Web 服务，通过调用 Minimax API（提供 API Key 占位符），实现“代码生成”和“智能问答”功能。
技术栈约束
语言版本：Java 21 (使用虚拟线程处理并发请求，使用 Record 定义 DTO)。
核心框架：Spring Boot 3.x (Web, Lombok)。
网络通信：使用 Java 11+ 原生 java.net.http.HttpClient (体现中间件底层控制能力) 或 OkHttp。
数据格式：JSON (使用 Jackson)。
外部服务：Minimax ChatCompletion API。
实验报告结构要求
请按照以下结构生成内容，并在“代码实现”部分提供完整的、可运行的 Java 代码：
1.  实验目的
    - 理解 Web Service 的基本原理（HTTP 请求/响应、RESTful 风格）。
    - 掌握 Java 后端如何通过 HTTP 客户端调用第三方 AI 大模型 API。
    - 实践中间件技术在系统集成中的应用（将 AI 能力集成到业务系统）。
2.  实验环境
    - JDK 21, Maven, Spring Boot 3.x, Minimax API。
3.  实验原理与设计
    - 架构图描述：客户端 -> Spring Boot Controller -> Minimax Service Client -> Minimax API -> 返回结果。
    - 数据流：用户输入 Prompt -> 封装 JSON -> POST 请求 -> Minimax -> 解析 JSON -> 返回 Markdown 格式代码/文本。
4.  核心代码实现
    请提供以下关键类的代码：
    - MinimaxConfig.java：配置类，读取 application.yml 中的 API Key 和 Group ID。
    - MinimaxService.java：核心中间件组件。封装 java.net.http.HttpClient，构建 POST 请求，处理 JSON 序列化与反序列化，调用 Minimax API。
    - ChatController.java：RESTful 接口，暴露 /api/chat/code 和 /api/chat/general 接口。
    - request/response 包：使用 Java record 定义 Minimax 的请求体（Message, Prompt）和响应体（Choices, Usage）。
5.  实验结果与测试
    - 展示 Postman 或 curl 的调用截图示例（用文字描述即可）。
    - 展示控制台日志，证明成功调用了 Web Service。
6.  实验总结
    - 分析 Java 在 Web Service 集成中的优势（强类型、生态成熟）。
    - 讨论遇到的困难（如 JSON 格式对齐、HTTP Header 鉴权）。
关键代码逻辑提示
Minimax API 调用细节：
    - URL: https://api.minimax.chat/v1/text/chatcompletion_v2 (或最新文档地址)。
    - Header: Authorization: Bearer {API_KEY}, Content-Type: application/json。
    - Body: 需包含 model (如 abab6-chat), messages 等字段。
异常处理：需要处理 HTTP 请求超时或 API 返回错误码的情况。
输出要求
代码必须包含详细注释，解释中间件层面的操作（如“构建 HTTP 请求体”、“设置连接超时”）。
报告语言需学术化、专业化。
补充建议（给你的）
在把上面的提示词发给 Claude Code 之后，你还需要做一点“收尾工作”来确保实验完美落地：
1.  配置 application.yml
    Claude 生成的代码通常会依赖配置文件，你需要确保你的项目里有这个文件，并填入你的 Key：
    yaml
    server:
      port: 8080
    minimax:
      api-key: 你的_API_KEY
      group-id: 你的_Group_ID
    
2.  检查 Java 21 特性
    如果 Claude 使用了 record (例如 public record ChatRequest(String model, List<Message> messages) {})，这正是 Java 14+ 引入、Java 21 强化的特性，非常适合用来做 DTO，能在实验报告里作为“使用了新特性”的加分项。
3.  Web Service 的体现
    在实验报告的“原理”部分，记得强调：虽然 Minimax 是 AI，但在 Java 眼里，它就是一个标准的 RESTful Web Service。你通过 HTTP 协议与其交互，这正是中间件技术的核心——异构系统的互联互通。