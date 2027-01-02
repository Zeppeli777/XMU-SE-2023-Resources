package main

import (
	"bufio"
	"encoding/json"
	"flag"
	"log"
	"net"
	"sync"
	"sync/atomic"
	"time"
)

type Envelope struct {
	Type      string `json:"type"`
	ClientID  string `json:"client_id,omitempty"`
	Topic     string `json:"topic,omitempty"`
	Payload   string `json:"payload,omitempty"`
	MessageID int64  `json:"message_id,omitempty"`
	Timestamp int64  `json:"timestamp,omitempty"`
	Error     string `json:"error,omitempty"`
}

type Message struct {
	ID        int64
	From      string
	Topic     string
	Payload   string
	Timestamp int64
}

type Subscriber struct {
	ID      string
	Topics  map[string]bool
	Pending []Message
	Active  bool
	Writer  chan Envelope
	Done    chan struct{}
}

type Broker struct {
	mu        sync.Mutex
	subs      map[string]*Subscriber
	topicSubs map[string]map[string]*Subscriber
	storage   map[string][]Message
	nextID    int64
}

func NewBroker() *Broker {
	return &Broker{
		subs:      map[string]*Subscriber{},
		topicSubs: map[string]map[string]*Subscriber{},
		storage:   map[string][]Message{},
	}
}

func (b *Broker) newMessage(from, topic, payload string) Message {
	return Message{
		ID:        atomic.AddInt64(&b.nextID, 1),
		From:      from,
		Topic:     topic,
		Payload:   payload,
		Timestamp: time.Now().Unix(),
	}
}

func (b *Broker) subscribe(clientID, topic string, writer chan Envelope, done chan struct{}) {
	b.mu.Lock()
	sub := b.subs[clientID]
	if sub == nil {
		sub = &Subscriber{ID: clientID, Topics: map[string]bool{}}
		b.subs[clientID] = sub
	}
	if !sub.Topics[topic] {
		sub.Topics[topic] = true
		if b.topicSubs[topic] == nil {
			b.topicSubs[topic] = map[string]*Subscriber{}
		}
		b.topicSubs[topic][clientID] = sub
	}
	sub.Active = true
	sub.Writer = writer
	sub.Done = done
	pending := append([]Message(nil), sub.Pending...)
	sub.Pending = nil
	b.mu.Unlock()

	// 转发：向该订阅者刷出离线待发消息
	for i, msg := range pending {
		env := Envelope{
			Type:      "deliver",
			ClientID:  msg.From,
			Topic:     msg.Topic,
			Payload:   msg.Payload,
			MessageID: msg.ID,
			Timestamp: msg.Timestamp,
		}
		select {
		case writer <- env:
			// 已投递
		default:
			b.mu.Lock()
			sub.Pending = append(sub.Pending, pending[i:]...)
			b.mu.Unlock()
			return
		}
	}
}

func (b *Broker) disconnect(clientID string, writer chan Envelope, done chan struct{}) {
	b.mu.Lock()
	sub := b.subs[clientID]
	if sub != nil && sub.Writer == writer && sub.Done == done {
		sub.Active = false
		sub.Writer = nil
		sub.Done = nil
	}
	b.mu.Unlock()
}

func (b *Broker) publish(msg Message) {
	b.mu.Lock()
	// 存储：按 Topic 将消息保存在内存中
	b.storage[msg.Topic] = append(b.storage[msg.Topic], msg)

	// Topic 路由：按 Topic 选择订阅者
	subs := b.topicSubs[msg.Topic]
	var targets []*Subscriber
	for _, sub := range subs {
		if sub.Active && sub.Writer != nil {
			targets = append(targets, sub)
		} else {
			sub.Pending = append(sub.Pending, msg)
		}
	}
	b.mu.Unlock()

	// 转发：投递给在线订阅者
	for _, sub := range targets {
		env := Envelope{
			Type:      "deliver",
			ClientID:  msg.From,
			Topic:     msg.Topic,
			Payload:   msg.Payload,
			MessageID: msg.ID,
			Timestamp: msg.Timestamp,
		}
		select {
		case sub.Writer <- env:
			// 已投递
		default:
			b.mu.Lock()
			sub.Pending = append(sub.Pending, msg)
			b.mu.Unlock()
		}
	}
}

func (b *Broker) sendAck(writer chan Envelope, msgType string, id int64, topic string) {
	writer <- Envelope{Type: "ack", MessageID: id, Topic: topic, Payload: msgType}
}

func (b *Broker) sendError(writer chan Envelope, errMsg string) {
	writer <- Envelope{Type: "error", Error: errMsg}
}

func (b *Broker) writeLoop(conn net.Conn, writer chan Envelope, done chan struct{}) {
	enc := json.NewEncoder(conn)
	for {
		select {
		case env := <-writer:
			if err := enc.Encode(env); err != nil {
				return
			}
		case <-done:
			return
		}
	}
}

func (b *Broker) handleConn(conn net.Conn) {
	defer conn.Close()

	writer := make(chan Envelope, 64)
	done := make(chan struct{})
	go b.writeLoop(conn, writer, done)

	scanner := bufio.NewScanner(conn)
	buf := make([]byte, 0, 1024)
	scanner.Buffer(buf, 1024*1024)

	var clientID string
	for scanner.Scan() {
		line := scanner.Text()
		var env Envelope
		if err := json.Unmarshal([]byte(line), &env); err != nil {
			b.sendError(writer, "invalid json")
			continue
		}

		switch env.Type {
		case "subscribe":
			if env.ClientID == "" || env.Topic == "" {
				b.sendError(writer, "subscribe requires client_id and topic")
				continue
			}
			clientID = env.ClientID
			b.subscribe(env.ClientID, env.Topic, writer, done)
			b.sendAck(writer, "subscribe", 0, env.Topic)
		case "publish":
			if env.Topic == "" {
				b.sendError(writer, "publish requires topic")
				continue
			}
			msg := b.newMessage(env.ClientID, env.Topic, env.Payload)
			b.publish(msg)
			b.sendAck(writer, "publish", msg.ID, env.Topic)
		default:
			b.sendError(writer, "unknown type")
		}
	}

	if err := scanner.Err(); err != nil {
		log.Printf("read error: %v", err)
	}

	if clientID != "" {
		b.disconnect(clientID, writer, done)
	}
	close(done)
}

func main() {
	addr := flag.String("addr", ":9000", "broker listen address")
	flag.Parse()

	ln, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatalf("listen failed: %v", err)
	}
	defer ln.Close()

	broker := NewBroker()
	log.Printf("broker listening on %s", *addr)

	for {
		conn, err := ln.Accept()
		if err != nil {
			log.Printf("accept error: %v", err)
			continue
		}
		log.Printf("connection from %s", conn.RemoteAddr())
		go broker.handleConn(conn)
	}
}
