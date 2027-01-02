package main

import (
    "bufio"
    "encoding/json"
    "flag"
    "fmt"
    "log"
    "os"
    "time"

    amqp "github.com/rabbitmq/amqp091-go"
)

type Message struct {
    Type      string `json:"type"`
    SenderID  string `json:"senderId"`
    Content   string `json:"content"`
    Timestamp int64  `json:"timestamp"`
}

const (
    exchangeChat   = "chat_room"
    queueHeartbeats = "heartbeats"
)

func main() {
    id := flag.String("id", "node-1", "node id")
    amqpURL := flag.String("amqp", "amqp://guest:guest@localhost:5672/", "rabbitmq url")
    flag.Parse()

    conn, err := amqp.Dial(*amqpURL)
    if err != nil {
        log.Fatalf("connect rabbitmq failed: %v", err)
    }
    defer conn.Close()

    chSub, err := conn.Channel()
    if err != nil {
        log.Fatalf("open channel(sub) failed: %v", err)
    }
    defer chSub.Close()

    chChatPub, err := conn.Channel()
    if err != nil {
        log.Fatalf("open channel(chat pub) failed: %v", err)
    }
    defer chChatPub.Close()

    chHbPub, err := conn.Channel()
    if err != nil {
        log.Fatalf("open channel(heartbeat pub) failed: %v", err)
    }
    defer chHbPub.Close()

    // 声明群聊 fanout Exchange
    if err := chChatPub.ExchangeDeclare(
        exchangeChat,
        "fanout",
        true,
        false,
        false,
        false,
        nil,
    ); err != nil {
        log.Fatalf("declare exchange failed: %v", err)
    }

    // 声明心跳队列（所有节点都往这里发）
    if _, err := chHbPub.QueueDeclare(
        queueHeartbeats,
        false,
        false,
        false,
        false,
        nil,
    ); err != nil {
        log.Fatalf("declare heartbeat queue failed: %v", err)
    }

    // 为本节点创建一个临时队列，绑定到群聊 Exchange
    q, err := chSub.QueueDeclare(
        "",
        false,
        true,
        true,
        false,
        nil,
    )
    if err != nil {
        log.Fatalf("declare chat queue failed: %v", err)
    }

    if err := chSub.QueueBind(
        q.Name,
        "",
        exchangeChat,
        false,
        nil,
    ); err != nil {
        log.Fatalf("bind chat queue failed: %v", err)
    }

    msgs, err := chSub.Consume(
        q.Name,
        "",
        true,
        true,
        false,
        false,
        nil,
    )
    if err != nil {
        log.Fatalf("consume chat queue failed: %v", err)
    }

    // Goroutine: 打印群聊消息
    go func() {
        for msg := range msgs {
            var m Message
            if err := json.Unmarshal(msg.Body, &m); err != nil {
                log.Printf("bad message: %v", err)
                continue
            }
            fmt.Printf("[%s] %s: %s\n", time.Unix(m.Timestamp, 0).Format("15:04:05"), m.SenderID, m.Content)
        }
    }()

    // Goroutine: 每 2 秒发送一次心跳
    go func() {
        ticker := time.NewTicker(2 * time.Second)
        defer ticker.Stop()
        for range ticker.C {
            hb := Message{
                Type:      "HEARTBEAT",
                SenderID:  *id,
                Content:   "ping",
                Timestamp: time.Now().Unix(),
            }
            body, _ := json.Marshal(hb)
            err := chHbPub.Publish(
                "",
                queueHeartbeats,
                false,
                false,
                amqp.Publishing{
                    ContentType: "application/json",
                    Body:        body,
                },
            )
            if err != nil {
                log.Printf("publish heartbeat failed: %v", err)
            }
        }
    }()

    // 主循环：读取命令行输入并发送到群聊
    scanner := bufio.NewScanner(os.Stdin)
    for scanner.Scan() {
        text := scanner.Text()
        if text == "" {
            continue
        }
        chat := Message{
            Type:      "CHAT",
            SenderID:  *id,
            Content:   text,
            Timestamp: time.Now().Unix(),
        }
        body, _ := json.Marshal(chat)
        if err := chChatPub.Publish(
            exchangeChat,
            "",
            false,
            false,
            amqp.Publishing{
                ContentType: "application/json",
                Body:        body,
            },
        ); err != nil {
            log.Printf("publish chat failed: %v", err)
        }
    }
    if err := scanner.Err(); err != nil {
        log.Printf("stdin error: %v", err)
    }
}
