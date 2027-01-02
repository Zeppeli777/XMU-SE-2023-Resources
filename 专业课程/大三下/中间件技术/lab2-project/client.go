package main

import (
	"bufio"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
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

func main() {
	addr := flag.String("addr", "127.0.0.1:9000", "broker address")
	mode := flag.String("mode", "sub", "mode: sub or pub")
	topic := flag.String("topic", "demo", "topic name")
	clientID := flag.String("id", "client-1", "client id (required for sub)")
	payload := flag.String("payload", "hello", "message payload for pub")
	flag.Parse()

	conn, err := net.Dial("tcp", *addr)
	if err != nil {
		log.Fatalf("connect failed: %v", err)
	}
	defer conn.Close()

	enc := json.NewEncoder(conn)
	dec := json.NewDecoder(bufio.NewReader(conn))

	switch *mode {
	case "sub":
		if *clientID == "" {
			log.Fatal("client id is required in sub mode")
		}
		sub := Envelope{Type: "subscribe", ClientID: *clientID, Topic: *topic}
		if err := enc.Encode(sub); err != nil {
			log.Fatalf("subscribe send failed: %v", err)
		}
		log.Printf("subscribed: client_id=%s topic=%s", *clientID, *topic)

		for {
			var env Envelope
			if err := dec.Decode(&env); err != nil {
				log.Fatalf("read failed: %v", err)
			}
			switch env.Type {
			case "deliver":
				fmt.Printf("deliver topic=%s id=%d ts=%d from=%s payload=%s\n",
					env.Topic, env.MessageID, env.Timestamp, env.ClientID, env.Payload)
			case "ack":
				fmt.Printf("ack %s topic=%s id=%d\n", env.Payload, env.Topic, env.MessageID)
			case "error":
				fmt.Printf("error: %s\n", env.Error)
			default:
				fmt.Printf("unknown: %+v\n", env)
			}
		}
	case "pub":
		pub := Envelope{Type: "publish", ClientID: *clientID, Topic: *topic, Payload: *payload}
		if err := enc.Encode(pub); err != nil {
			log.Fatalf("publish send failed: %v", err)
		}

		_ = conn.SetReadDeadline(time.Now().Add(5 * time.Second))
		var env Envelope
		if err := dec.Decode(&env); err != nil {
			log.Fatalf("publish ack failed: %v", err)
		}
		if env.Type == "ack" {
			fmt.Printf("published topic=%s id=%d\n", env.Topic, env.MessageID)
			return
		}
		if env.Type == "error" {
			fmt.Printf("error: %s\n", env.Error)
			return
		}
		fmt.Printf("unexpected response: %+v\n", env)
	case "help":
		flag.Usage()
		os.Exit(0)
	default:
		log.Fatalf("unknown mode: %s", *mode)
	}
}
