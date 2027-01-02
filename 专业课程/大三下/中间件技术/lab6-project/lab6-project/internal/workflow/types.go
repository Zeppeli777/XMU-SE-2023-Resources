package workflow

import (
	"os"
	"strings"
)

type NodeType string

const (
	NodeTask     NodeType = "task"
	NodeApproval NodeType = "approval"
)

type Definition struct {
	Name  string `yaml:"name" json:"name"`
	Nodes []Node `yaml:"nodes" json:"nodes"`
}

type Node struct {
	ID      string   `yaml:"id" json:"id"`
	Type    NodeType `yaml:"type" json:"type"`
	Action  string   `yaml:"action,omitempty" json:"action,omitempty"`
	Key     string   `yaml:"key,omitempty" json:"key,omitempty"`
	Value   string   `yaml:"value,omitempty" json:"value,omitempty"`
	Expect  string   `yaml:"expect,omitempty" json:"expect,omitempty"`
	Message string   `yaml:"message,omitempty" json:"message,omitempty"`
}

func LoadFromFile(path string) (Definition, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return Definition{}, err
	}

	var (
		def     Definition
		current *Node
	)

	lines := strings.Split(string(data), "\n")
	for _, raw := range lines {
		line := strings.TrimRight(raw, "\r")
		trimmed := strings.TrimSpace(line)
		if trimmed == "" || strings.HasPrefix(trimmed, "#") || trimmed == "nodes:" {
			continue
		}

		if !strings.HasPrefix(line, " ") && strings.HasPrefix(trimmed, "name:") {
			def.Name = parseValue(strings.TrimPrefix(trimmed, "name:"))
			continue
		}

		if strings.HasPrefix(trimmed, "- ") {
			if current != nil {
				def.Nodes = append(def.Nodes, *current)
			}
			current = &Node{}
			assignField(current, strings.TrimPrefix(trimmed, "- "))
			continue
		}

		if current != nil {
			assignField(current, trimmed)
		}
	}

	if current != nil {
		def.Nodes = append(def.Nodes, *current)
	}

	return def, nil
}

func assignField(node *Node, line string) {
	parts := strings.SplitN(line, ":", 2)
	if len(parts) != 2 {
		return
	}
	key := strings.TrimSpace(parts[0])
	value := parseValue(parts[1])

	switch key {
	case "id":
		node.ID = value
	case "type":
		node.Type = NodeType(value)
	case "action":
		node.Action = value
	case "key":
		node.Key = value
	case "value":
		node.Value = value
	case "expect":
		node.Expect = value
	case "message":
		node.Message = value
	}
}

func parseValue(raw string) string {
	value := strings.TrimSpace(raw)
	value = strings.Trim(value, `"`)
	return value
}
