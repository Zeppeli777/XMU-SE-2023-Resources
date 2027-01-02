# Go 消息中间件实验

这是一个用 Go 实现的简易消息中间件实验，包含 broker（服务端）和 client（客户端）。

特性：
- Store and forward：broker 将消息先写入内存 map，再转发给订阅者。
- Topic 模式：多个客户端可以订阅同一个 Topic，实现一对多广播。
- 离线队列：每个订阅者在内存中有一个待发队列，便于重连后补发。
- 协议：TCP 长连接 + JSON 行文本协议。

## Protocol（JSON Line）

每一行是一条 JSON 对象。

Subscribe：
```
{"type":"subscribe","client_id":"client-a","topic":"demo"}
```

Publish：
```
{"type":"publish","client_id":"sender","topic":"demo","payload":"hello"}
```

Deliver（server -> client）：
```
{"type":"deliver","client_id":"sender","topic":"demo","payload":"hello","message_id":1,"timestamp":1711700000}
```

Ack（server -> client）：
```
{"type":"ack","topic":"demo","message_id":1,"payload":"publish"}
```

Error（server -> client）：
```
{"type":"error","error":"invalid json"}
```

## 本地构建与运行

启动 broker：
```
go run broker.go -addr :9000
```

启动订阅者：
```
go run client.go -mode sub -addr 127.0.0.1:9000 -topic demo -id client-a
```

发布消息：
```
go run client.go -mode pub -addr 127.0.0.1:9000 -topic demo -id sender -payload "hello from pub"
```

## 两台公网云服务器完整演示

假设：
- Server A（public IP）：运行 broker
- Server B（public IP）：运行一个订阅者
- 另一个订阅者运行在 Server A（与 broker 同机）

### 1）Server A：启动 broker

```
cd /path/to/lab2-project

go run broker.go -addr :9000
```

请确保防火墙与安全组放通 9000 端口。

### 2）Server B：启动订阅者

```
cd /path/to/lab2-project

go run client.go -mode sub -addr <SERVER_A_PUBLIC_IP>:9000 -topic demo -id client-b
```

### 3）Server A：启动另一个订阅者（与 broker 同机）

```
cd /path/to/lab2-project

go run client.go -mode sub -addr 127.0.0.1:9000 -topic demo -id client-a
```

### 4）在 Server A 或 Server B 发布消息

```
go run client.go -mode pub -addr <SERVER_A_PUBLIC_IP>:9000 -topic demo -id sender -payload "hello cloud"
```

此时两端订阅者都应收到消息。

## 无公网 IP 的本地主机

本地主机可以主动连接到 Server A（public IP），用于订阅或发布：

```
go run client.go -mode sub -addr <SERVER_A_PUBLIC_IP>:9000 -topic demo -id local-client
```

如果本地网络对外网端口限制较多，可使用允许的端口或 VPN 访问 Server A。

## 说明

- broker 仅在内存中保存消息，重启后存储与队列都会丢失。
- 离线订阅者的消息会进入内存队列，客户端使用同一 client id 重连后可补发。
