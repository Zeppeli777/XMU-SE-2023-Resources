package protocol

import (
	"fmt"
	"strconv"
	"strings"
)

type Command struct {
	Name  string
	Key   string
	Value string
	TTL   int64
}

func Parse(line string) (Command, error) {
	fields := strings.Fields(strings.TrimSpace(line))
	if len(fields) == 0 {
		return Command{}, fmt.Errorf("empty command")
	}

	name := strings.ToUpper(fields[0])
	cmd := Command{Name: name}

	switch name {
	case "PING", "SAVE", "KEYS":
		if len(fields) != 1 {
			return Command{}, fmt.Errorf("%s does not take arguments", name)
		}
		return cmd, nil
	case "GET", "DEL":
		if len(fields) != 2 {
			return Command{}, fmt.Errorf("%s requires <key>", name)
		}
		cmd.Key = fields[1]
		return cmd, nil
	case "EXPIRE":
		if len(fields) != 3 {
			return Command{}, fmt.Errorf("EXPIRE requires <key> <ttl_ms>")
		}
		ttl, err := parseTTL(fields[2])
		if err != nil {
			return Command{}, err
		}
		cmd.Key = fields[1]
		cmd.TTL = ttl
		return cmd, nil
	case "SET":
		if len(fields) < 3 {
			return Command{}, fmt.Errorf("SET requires <key> <value> [ttl_ms]")
		}
		cmd.Key = fields[1]
		if len(fields) == 3 {
			cmd.Value = fields[2]
			return cmd, nil
		}
		if ttl, err := strconv.ParseInt(fields[len(fields)-1], 10, 64); err == nil {
			cmd.TTL = ttl
			cmd.Value = strings.Join(fields[2:len(fields)-1], " ")
		} else {
			cmd.Value = strings.Join(fields[2:], " ")
		}
		if cmd.Value == "" {
			return Command{}, fmt.Errorf("SET requires a non-empty value")
		}
		return cmd, nil
	default:
		return Command{}, fmt.Errorf("unknown command %q", name)
	}
}

func parseTTL(raw string) (int64, error) {
	ttl, err := strconv.ParseInt(raw, 10, 64)
	if err != nil || ttl <= 0 {
		return 0, fmt.Errorf("ttl must be a positive integer in milliseconds")
	}
	return ttl, nil
}
