package main

import (
    "encoding/json"
    "flag"
    "fmt"
    "log"
    "sync"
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
    queueHeartbeats = "heartbeats"
)

func main() {
    amqpURL := flag.String("amqp", "amqp://guest:guest@localhost:5672/", "rabbitmq url")
    flag.Parse()

    conn, err := amqp.Dial(*amqpURL)
    if err != nil {
        log.Fatalf("connect rabbitmq failed: %v", err)
    }
    defer conn.Close()

    chConsume, err := conn.Channel()
    if err != nil {
        log.Fatalf("open channel(consume) failed: %v", err)
    }
    defer chConsume.Close()

    // 声明心跳队列
    if _, err := chConsume.QueueDeclare(
        queueHeartbeats,
        false,
        false,
        false,
        false,
        nil,
    ); err != nil {
        log.Fatalf("declare heartbeat queue failed: %v", err)
    }

    msgs, err := chConsume.Consume(
        queueHeartbeats,
        "",
        true,
        false,
        false,
        false,
        nil,
    )
    if err != nil {
        log.Fatalf("consume heartbeat queue failed: %v", err)
    }

    lastSeen := make(map[string]time.Time)
    alerted := make(map[string]bool)
    var mu sync.Mutex

    // Goroutine: 处理心跳
    go func() {
        for msg := range msgs {
            var m Message
            if err := json.Unmarshal(msg.Body, &m); err != nil {
                log.Printf("bad message: %v", err)
                continue
            }
            if m.Type != "HEARTBEAT" || m.SenderID == "" {
                continue
            }
            mu.Lock()
            lastSeen[m.SenderID] = time.Now()
            // 收到心跳即清除警报状态
            delete(alerted, m.SenderID)
            mu.Unlock()
        }
    }()

    ticker := time.NewTicker(1 * time.Second)
    defer ticker.Stop()

    for range ticker.C {
        now := time.Now()
        mu.Lock()
        for id, ts := range lastSeen {
            if now.Sub(ts) > 5*time.Second {
                if !alerted[id] {
                    // 控制台红色输出
                    fmt.Printf("\033[31m[ALERT] Node %s is down!\033[0m\n", id)
                    alerted[id] = true
                }
            }
        }
        mu.Unlock()
    }
}
