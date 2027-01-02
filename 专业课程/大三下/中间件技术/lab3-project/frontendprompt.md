### 补充任务：增加简单的前端展示页面 (Vue 3)

为了让实验演示更直观，请在项目中补充一个简单的单页面应用 (SPA) 前端。

#### 技术栈要求
- **框架**：Vue 3 (使用 Composition API 和 `<script setup>` 语法)。
- **UI 组件库**：Element Plus (使用 CDN 方式引入，无需构建工具，方便直接在浏览器打开)。
- **HTTP 请求**：Axios (使用 CDN 方式引入)。

#### 页面功能需求
1. **聊天/代码生成区域**：
   - 一个文本输入框 (`el-input` type="textarea")，用于输入用户的提示词（例如：“用Java写一个单例模式”）。
   - 一个“发送请求”按钮 (`el-button`)。
2. **结果展示区域**：
   - 一个显示区域 (`el-card` 或 `div`)，用于展示后端返回的文本或代码。
   - 需要处理“加载中”状态（按钮显示 loading）。
3. **交互逻辑**：
   - 点击按钮后，调用后端的 `/api/chat/code` 接口。
   - 将后端返回的数据渲染到页面上。

#### 关键中间件知识点 (重要)
- **跨域处理 (CORS)**：由于前端是静态文件，后端是 Spring Boot，请在 Java 后端 Controller 中添加 `@CrossOrigin` 注解，或者配置全局 CORS，以解决浏览器的跨域限制问题。这是 Web Service 集成的常见问题，请在实验报告中简要提及。

#### 输出内容
- 提供一个 `index.html` 文件代码，其中包含 Vue 3、Element Plus 和 Axios 的 CDN 链接，以及内嵌的 JS 逻辑。这样我可以直接双击打开 HTML 文件进行测试，无需配置 Node.js 环境。