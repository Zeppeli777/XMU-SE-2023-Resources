## 启动方式

### step1
准备环境

### step2
将src\main\resources\application.yml中的api-key和group-id替换为自己的值

### step3
1. **方式一（推荐）**：将 index.html 移到 Spring Boot 静态资源目录：

```bash
mv src/main/resources/index.html src/main/resources/static/
mvn spring-boot:run
# 然后访问 http://localhost:8080
```

2. **方式二**：使用独立 HTTP 服务器：

```bash
# 启动 Spring Boot 后端（8080端口）
mvn spring-boot:run

# 另开终端启动前端服务器
cd src/main/resources
python -m http.server 8081
# 访问 http://localhost:8081/index.html
```

> **注意**：由于 CORS 限制，不能直接通过 `file://` 协议打开 HTML 文件，必须通过 HTTP 服务访问。