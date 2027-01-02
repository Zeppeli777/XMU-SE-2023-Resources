package engine

import (
	"fmt"
	"sync"
	"time"

	"lab6-project/internal/clients"
	"lab6-project/internal/workflow"
)

type Config struct {
	RegistryAddr string
}

type WorkflowState string

const (
	StateRunning         WorkflowState = "running"
	StateWaitingApproval WorkflowState = "waiting_approval"
	StateCompleted       WorkflowState = "completed"
	StateFailed          WorkflowState = "failed"
)

type NodeState string

const (
	NodePending NodeState = "pending"
	NodeRunning NodeState = "running"
	NodeWaiting NodeState = "waiting_approval"
	NodeDone    NodeState = "completed"
	NodeFailed  NodeState = "failed"
)

type WorkflowInstance struct {
	ID          string         `json:"id"`
	Name        string         `json:"name"`
	State       WorkflowState  `json:"state"`
	Nodes       []NodeInstance `json:"nodes"`
	Context     map[string]any `json:"context"`
	CreatedAt   int64          `json:"createdAt"`
	CompletedAt int64          `json:"completedAt,omitempty"`
}

type NodeInstance struct {
	ID      string    `json:"id"`
	Type    string    `json:"type"`
	Action  string    `json:"action,omitempty"`
	State   NodeState `json:"state"`
	Error   string    `json:"error,omitempty"`
	Message string    `json:"message,omitempty"`
}

type Approval struct {
	ID         string `json:"id"`
	WorkflowID string `json:"workflowId"`
	NodeID     string `json:"nodeId"`
	Message    string `json:"message"`
	Status     string `json:"status"`
}

type Engine struct {
	cfg       Config
	mu        sync.Mutex
	instances map[string]*WorkflowInstance
	approvals map[string]*Approval
	counter   int
}

func New(cfg Config) *Engine {
	return &Engine{
		cfg:       cfg,
		instances: map[string]*WorkflowInstance{},
		approvals: map[string]*Approval{},
	}
}

func (e *Engine) Submit(def workflow.Definition) WorkflowInstance {
	e.mu.Lock()
	e.counter++
	id := fmt.Sprintf("wf-%d", e.counter)
	instance := &WorkflowInstance{
		ID:        id,
		Name:      def.Name,
		State:     StateRunning,
		Context:   map[string]any{},
		CreatedAt: time.Now().UnixMilli(),
	}
	for _, node := range def.Nodes {
		instance.Nodes = append(instance.Nodes, NodeInstance{
			ID:      node.ID,
			Type:    string(node.Type),
			Action:  node.Action,
			Message: node.Message,
			State:   NodePending,
		})
	}
	e.instances[id] = instance
	e.mu.Unlock()

	go e.run(def, id)
	return e.Get(id)
}

func (e *Engine) List() []WorkflowInstance {
	e.mu.Lock()
	defer e.mu.Unlock()
	out := make([]WorkflowInstance, 0, len(e.instances))
	for _, inst := range e.instances {
		out = append(out, *cloneInstance(inst))
	}
	return out
}

func (e *Engine) Get(id string) WorkflowInstance {
	e.mu.Lock()
	defer e.mu.Unlock()
	return *cloneInstance(e.instances[id])
}

func (e *Engine) ListApprovals() []Approval {
	e.mu.Lock()
	defer e.mu.Unlock()
	out := make([]Approval, 0, len(e.approvals))
	for _, approval := range e.approvals {
		out = append(out, *approval)
	}
	return out
}

func (e *Engine) ResolveApproval(id string, approve bool) error {
	e.mu.Lock()
	approval, ok := e.approvals[id]
	if !ok {
		e.mu.Unlock()
		return fmt.Errorf("approval not found")
	}
	if approval.Status != "pending" {
		e.mu.Unlock()
		return fmt.Errorf("approval already resolved")
	}
	approval.Status = map[bool]string{true: "approved", false: "rejected"}[approve]
	instance := e.instances[approval.WorkflowID]
	nodeIndex := findNodeIndex(instance.Nodes, approval.NodeID)
	if nodeIndex >= 0 {
		if approve {
			instance.Nodes[nodeIndex].State = NodeDone
			instance.State = StateRunning
		} else {
			instance.Nodes[nodeIndex].State = NodeFailed
			instance.Nodes[nodeIndex].Error = "approval rejected"
			instance.State = StateFailed
			instance.CompletedAt = time.Now().UnixMilli()
		}
	}
	e.mu.Unlock()
	return nil
}

func (e *Engine) run(def workflow.Definition, instanceID string) {
	for _, node := range def.Nodes {
		e.mu.Lock()
		instance := e.instances[instanceID]
		if instance.State == StateFailed {
			e.mu.Unlock()
			return
		}
		index := findNodeIndex(instance.Nodes, node.ID)
		instance.Nodes[index].State = NodeRunning
		e.mu.Unlock()

		switch node.Type {
		case workflow.NodeTask:
			if err := e.executeTask(instanceID, node); err != nil {
				e.mu.Lock()
				instance := e.instances[instanceID]
				instance.Nodes[index].State = NodeFailed
				instance.Nodes[index].Error = err.Error()
				instance.State = StateFailed
				instance.CompletedAt = time.Now().UnixMilli()
				e.mu.Unlock()
				return
			}
			e.mu.Lock()
			e.instances[instanceID].Nodes[index].State = NodeDone
			e.mu.Unlock()
		case workflow.NodeApproval:
			approvalID := fmt.Sprintf("%s:%s", instanceID, node.ID)
			e.mu.Lock()
			e.approvals[approvalID] = &Approval{
				ID:         approvalID,
				WorkflowID: instanceID,
				NodeID:     node.ID,
				Message:    node.Message,
				Status:     "pending",
			}
			e.instances[instanceID].Nodes[index].State = NodeWaiting
			e.instances[instanceID].State = StateWaitingApproval
			e.mu.Unlock()
			return
		}
	}

	e.mu.Lock()
	instance := e.instances[instanceID]
	if instance.State == StateRunning {
		instance.State = StateCompleted
		instance.CompletedAt = time.Now().UnixMilli()
	}
	e.mu.Unlock()
}

func (e *Engine) ContinueApprovedWorkflows(def workflow.Definition) {
	e.mu.Lock()
	instances := make([]string, 0)
	for id, instance := range e.instances {
		if instance.State == StateRunning {
			instances = append(instances, id)
		}
	}
	e.mu.Unlock()

	for _, instanceID := range instances {
		go e.resume(def, instanceID)
	}
}

func (e *Engine) resume(def workflow.Definition, instanceID string) {
	startedApproval := false
	for _, node := range def.Nodes {
		e.mu.Lock()
		instance := e.instances[instanceID]
		index := findNodeIndex(instance.Nodes, node.ID)
		state := instance.Nodes[index].State
		e.mu.Unlock()

		if state == NodeDone {
			if node.Type == workflow.NodeApproval {
				startedApproval = true
			}
			continue
		}
		if node.Type == workflow.NodeApproval && startedApproval {
			continue
		}
		if node.Type == workflow.NodeApproval {
			return
		}

		e.mu.Lock()
		resumeInstance := e.instances[instanceID]
		resumeInstance.Nodes[index].State = NodeRunning
		e.mu.Unlock()

		if err := e.executeTask(instanceID, node); err != nil {
			e.mu.Lock()
			instance := e.instances[instanceID]
			instance.Nodes[index].State = NodeFailed
			instance.Nodes[index].Error = err.Error()
			instance.State = StateFailed
			instance.CompletedAt = time.Now().UnixMilli()
			e.mu.Unlock()
			return
		}

		e.mu.Lock()
		e.instances[instanceID].Nodes[index].State = NodeDone
		e.mu.Unlock()
	}

	e.mu.Lock()
	instance := e.instances[instanceID]
	if instance.State == StateRunning {
		instance.State = StateCompleted
		instance.CompletedAt = time.Now().UnixMilli()
	}
	e.mu.Unlock()
}

func (e *Engine) executeTask(instanceID string, node workflow.Node) error {
	e.mu.Lock()
	instance := e.instances[instanceID]
	e.mu.Unlock()

	switch node.Action {
	case "discover_kv":
		service, err := clients.DiscoverKV(e.cfg.RegistryAddr)
		if err != nil {
			return err
		}
		addr := fmt.Sprintf("%s:%d", service.Host, service.Port)
		e.mu.Lock()
		instance.Context["kvAddr"] = addr
		instance.Context["service"] = service
		e.mu.Unlock()
		return nil
	case "kv_set":
		addr, _ := instance.Context["kvAddr"].(string)
		if addr == "" {
			return fmt.Errorf("kv service address missing")
		}
		if err := clients.KVSet(addr, node.Key, node.Value); err != nil {
			return err
		}
		e.mu.Lock()
		instance.Context["setKey"] = node.Key
		instance.Context["setValue"] = node.Value
		e.mu.Unlock()
		return nil
	case "kv_get":
		addr, _ := instance.Context["kvAddr"].(string)
		if addr == "" {
			return fmt.Errorf("kv service address missing")
		}
		value, err := clients.KVGet(addr, node.Key)
		if err != nil {
			return err
		}
		if node.Expect != "" && value != node.Expect {
			return fmt.Errorf("expected %q, got %q", node.Expect, value)
		}
		e.mu.Lock()
		instance.Context["getValue"] = value
		e.mu.Unlock()
		return nil
	case "summarize":
		addr, _ := instance.Context["kvAddr"].(string)
		value, _ := instance.Context["getValue"].(string)
		key := node.Key
		if key == "" {
			if fromCtx, ok := instance.Context["setKey"].(string); ok {
				key = fromCtx
			}
		}
		summary := fmt.Sprintf("KV workflow verified via %s, key=%s, value=%s", addr, key, value)
		e.mu.Lock()
		instance.Context["summary"] = summary
		e.mu.Unlock()
		return nil
	default:
		return fmt.Errorf("unsupported task action %q", node.Action)
	}
}

func findNodeIndex(nodes []NodeInstance, id string) int {
	for i, node := range nodes {
		if node.ID == id {
			return i
		}
	}
	return -1
}

func cloneInstance(instance *WorkflowInstance) *WorkflowInstance {
	if instance == nil {
		return &WorkflowInstance{}
	}
	cloned := *instance
	cloned.Nodes = append([]NodeInstance(nil), instance.Nodes...)
	cloned.Context = map[string]any{}
	for key, value := range instance.Context {
		cloned.Context[key] = value
	}
	return &cloned
}
