package clients

import (
	"bufio"
	"encoding/json"
	"fmt"
	"net"
	"strings"
	"time"
)

type ServiceInstance struct {
	ID      string `json:"id"`
	Service string `json:"service"`
	Host    string `json:"host"`
	Port    int    `json:"port"`
}

func DiscoverKV(registryAddr string) (ServiceInstance, error) {
	resp, err := sendCommand(registryAddr, "DISCOVER kv-store")
	if err != nil {
		return ServiceInstance{}, err
	}
	if resp == "$nil" {
		return ServiceInstance{}, fmt.Errorf("no kv-store service discovered")
	}
	if !strings.HasPrefix(resp, "$") {
		return ServiceInstance{}, fmt.Errorf("unexpected registry response: %s", resp)
	}

	var instances []ServiceInstance
	if err := json.Unmarshal([]byte(strings.TrimPrefix(resp, "$")), &instances); err != nil {
		return ServiceInstance{}, err
	}
	if len(instances) == 0 {
		return ServiceInstance{}, fmt.Errorf("no kv-store service discovered")
	}
	return instances[0], nil
}

func sendCommand(addr, command string) (string, error) {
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
