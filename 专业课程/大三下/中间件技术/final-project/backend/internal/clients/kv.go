package clients

import (
	"bufio"
	"fmt"
	"net"
	"strings"
	"time"
)

func KVSet(addr, key, value string) error {
	resp, err := sendKV(addr, fmt.Sprintf("SET %s %s", key, value))
	if err != nil {
		return err
	}
	if resp != "+OK" {
		return fmt.Errorf("unexpected kv response: %s", resp)
	}
	return nil
}

func KVGet(addr, key string) (string, error) {
	resp, err := sendKV(addr, "GET "+key)
	if err != nil {
		return "", err
	}
	if resp == "$nil" {
		return "", fmt.Errorf("key %s not found", key)
	}
	if !strings.HasPrefix(resp, "$") {
		return "", fmt.Errorf("unexpected kv response: %s", resp)
	}
	return strings.TrimPrefix(resp, "$"), nil
}

func sendKV(addr, command string) (string, error) {
	conn, err := net.DialTimeout("tcp", addr, 2*time.Second)
	if err != nil {
		return "", err
	}
	defer conn.Close()

	if _, err := fmt.Fprintf(conn, "%s\n", command); err != nil {
		return "", err
	}
	response, err := bufio.NewReader(conn).ReadString('\n')
	if err != nil {
		return "", err
	}
	return strings.TrimSpace(response), nil
}
