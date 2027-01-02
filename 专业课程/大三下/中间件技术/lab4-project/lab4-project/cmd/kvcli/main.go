package main

import (
	"bufio"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
	"strings"
	"time"
)

func main() {
	addr := flag.String("addr", "127.0.0.1:9100", "kv server address")
	timeout := flag.Duration("timeout", 3*time.Second, "dial timeout")
	flag.Parse()

	conn, err := net.DialTimeout("tcp", *addr, *timeout)
	if err != nil {
		log.Fatalf("connect failed: %v", err)
	}
	defer conn.Close()

	reader := bufio.NewReader(conn)

	if flag.NArg() > 0 {
		command := strings.Join(flag.Args(), " ")
		if _, err := fmt.Fprintf(conn, "%s\n", command); err != nil {
			log.Fatalf("send failed: %v", err)
		}
		response, err := reader.ReadString('\n')
		if err != nil {
			log.Fatalf("read failed: %v", err)
		}
		fmt.Print(response)
		return
	}

	stdin := bufio.NewScanner(os.Stdin)
	fmt.Println("connected; enter commands, or Ctrl+C to exit")
	for stdin.Scan() {
		line := strings.TrimSpace(stdin.Text())
		if line == "" {
			continue
		}
		if _, err := fmt.Fprintf(conn, "%s\n", line); err != nil {
			log.Fatalf("send failed: %v", err)
		}
		response, err := reader.ReadString('\n')
		if err != nil {
			log.Fatalf("read failed: %v", err)
		}
		fmt.Print(response)
	}

	if err := stdin.Err(); err != nil {
		log.Fatalf("stdin failed: %v", err)
	}
}
