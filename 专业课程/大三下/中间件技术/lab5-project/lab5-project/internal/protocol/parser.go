package protocol

import (
	"fmt"
	"strconv"
	"strings"
)

type Command struct {
	Name       string
	Service    string
	Host       string
	Port       int
	MetaJSON   string
	InstanceID string
}

func Parse(line string) (Command, error) {
	fields := strings.Fields(strings.TrimSpace(line))
	if len(fields) == 0 {
		return Command{}, fmt.Errorf("empty command")
	}

	cmd := Command{Name: strings.ToUpper(fields[0])}
	switch cmd.Name {
	case "LIST":
		if len(fields) != 1 {
			return Command{}, fmt.Errorf("LIST does not take arguments")
		}
	case "HEARTBEAT", "DEREGISTER":
		if len(fields) != 2 {
			return Command{}, fmt.Errorf("%s requires <instance_id>", cmd.Name)
		}
		cmd.InstanceID = fields[1]
	case "DISCOVER":
		if len(fields) != 2 {
			return Command{}, fmt.Errorf("DISCOVER requires <service>")
		}
		cmd.Service = fields[1]
	case "REGISTER":
		if len(fields) < 4 {
			return Command{}, fmt.Errorf("REGISTER requires <service> <host> <port> [meta_json]")
		}
		port, err := strconv.Atoi(fields[3])
		if err != nil || port <= 0 {
			return Command{}, fmt.Errorf("port must be a positive integer")
		}
		cmd.Service = fields[1]
		cmd.Host = fields[2]
		cmd.Port = port
		if len(fields) > 4 {
			cmd.MetaJSON = strings.Join(fields[4:], " ")
		}
	default:
		return Command{}, fmt.Errorf("unknown command %q", cmd.Name)
	}
	return cmd, nil
}
