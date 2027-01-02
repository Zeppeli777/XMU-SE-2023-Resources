# Lab1 Project (Go + RabbitMQ MVP)

基于 RabbitMQ 的极简群聊 + 心跳看门狗示例。

## 文件
- chat_node.go
- watchdog.go

## 依赖
- Go 1.20+ (1.18+ 也可)
- Linux 服务器可访问 RabbitMQ

## 快速运行 (Linux)
1. 用 Docker 启动 RabbitMQ:
   ```bash
   docker run -d --hostname rabbit --name rabbitmq \
     -p 5672:5672 -p 15672:15672 \
     rabbitmq:3-management
   ```
2. 编译:
   ```bash
   make build
   ```
3. 终端 1:
   ```bash
   ./bin/watchdog
   ```
4. 终端 2:
   ```bash
   ./bin/chat_node -id node1
   ```
5. 终端 3:
   ```bash
   ./bin/chat_node -id node2
   ```
6. 手动 Ctrl+C 结束 node2，约 5-6 秒后应出现报警。

## 自定义 RabbitMQ 地址
RabbitMQ 在远端时，用 `-amqp` 参数指定:
```bash
./bin/watchdog -amqp amqp://user:pass@host:5672/
./bin/chat_node -id node1 -amqp amqp://user:pass@host:5672/
```

## 两台公网服务器部署建议
推荐将 RabbitMQ 部署在 A 服务器，A 同时运行 watchdog + chat_node，B 运行另一个 chat_node。

1. A 服务器启动 RabbitMQ 并开放端口 5672（必要）与 15672（可选）。
2. RabbitMQ 默认禁止 guest 远程登录，建议创建新用户：
   ```bash
   docker exec -it rabbitmq rabbitmqctl add_user labuser labpass
   docker exec -it rabbitmq rabbitmqctl set_permissions -p / labuser ".*" ".*" ".*"
   ```
3. 在 A 服务器运行：
   ```bash
   ./bin/watchdog -amqp amqp://labuser:labpass@A公网IP:5672/
   ./bin/chat_node -id node1 -amqp amqp://labuser:labpass@A公网IP:5672/
   ```
4. 在 B 服务器运行：
   ```bash
   ./bin/chat_node -id node2 -amqp amqp://labuser:labpass@A公网IP:5672/
   ```
