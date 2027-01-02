# 文件上传到MinIO系统

这是一个基于Spring Boot和Thymeleaf的文件上传系统，可以将文件上传到MinIO对象存储服务器。

## 功能特点

- 使用Thymeleaf构建美观的文件上传界面
- 支持文件上传到MinIO服务器
- 文件以组号命名存储
- 提供文件访问链接

## 技术栈

- Spring Boot 2.7.5
- Thymeleaf
- MinIO
- Java 11

## 配置说明

### MinIO服务器配置

当前配置使用测试环境：
- URL: http://123.249.66.132:9000
- 用户名: admin
- 密码: JavaEE20251014
- 存储桶: assign1

如需切换到生产环境，请修改`application.properties`文件中的`minio.url`为：
```
minio.url=http://124.70.108.214:9000
```

## 运行方式

1. 确保已安装Java 11和Maven
2. 在项目根目录运行以下命令：
   ```
   mvn clean install
   mvn spring-boot:run
   ```
3. 访问 http://localhost:8080

## 使用说明

1. 在上传页面输入组号
2. 选择要上传的文件（建议不要上传过大文件）
3. 点击"上传文件"按钮
4. 上传成功后会显示文件访问链接

## 注意事项

- 文件大小限制为10MB
- 文件将以组号命名，保留原文件扩展名
- 文件访问链接有效期为7天