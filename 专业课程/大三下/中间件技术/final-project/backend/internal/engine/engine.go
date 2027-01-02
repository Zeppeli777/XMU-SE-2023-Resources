package engine

import (
	"fmt"
	"sync"
	"time"

	"final-project/backend/internal/clients"
	"final-project/backend/internal/llm"
	"final-project/backend/internal/memory"
	"final-project/backend/internal/reactor"
	"final-project/backend/internal/tools"
	"final-project/backend/internal/workflow"
)

type Config struct {
	RegistryAddr string
	KVEnabled    bool
	LLM          llm.Config
}

type ServiceStatus struct {
	Name     string                  `json:"name"`
	Instance clients.ServiceInstance `json:"instance,omitempty"`
	Online   bool                    `json:"online"`
	Error    string                  `json:"error,omitempty"`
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

type RuntimeStatus struct {
	KVEnabled bool       `json:"kvEnabled"`
	LLM       llm.Status `json:"llm"`
}

type Engine struct {
	cfg       Config
	mu        sync.Mutex
	instances map[string]*WorkflowInstance
	defs      map[string]workflow.Definition
	approvals map[string]*Approval
	counter   int
	reactor   *reactor.Runner
}

func New(cfg Config) *Engine {
	return &Engine{
		cfg:       cfg,
		instances: map[string]*WorkflowInstance{},
		defs:      map[string]workflow.Definition{},
		approvals: map[string]*Approval{},
		reactor:   reactor.NewRunner(tools.NewRegistry(cfg.LLM)),
	}
}

func (e *Engine) Submit(def workflow.Definition) WorkflowInstance {
	return e.SubmitWithContext(def, nil)
}

func (e *Engine) SubmitWithContext(def workflow.Definition, initialContext map[string]any) WorkflowInstance {
	e.mu.Lock()
	e.counter++
	id := fmt.Sprintf("wf-%d", e.counter)
	context := map[string]any{}
	for key, value := range initialContext {
		context[key] = value
	}
	context["workflowID"] = id
	context["workflowName"] = def.Name

	instance := &WorkflowInstance{
		ID:        id,
		Name:      def.Name,
		State:     StateRunning,
		Context:   context,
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
	e.defs[id] = def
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

func (e *Engine) ListServices() []ServiceStatus {
	if !e.cfg.KVEnabled {
		return []ServiceStatus{{
			Name:   "kv-store",
			Online: false,
			Error:  "kv integration disabled; assignment flow can run without it",
		}}
	}

	service, err := clients.DiscoverKV(e.cfg.RegistryAddr)
	if err != nil {
		return []ServiceStatus{{
			Name:   "kv-store",
			Online: false,
			Error:  err.Error(),
		}}
	}

	return []ServiceStatus{{
		Name:     "kv-store",
		Instance: service,
		Online:   true,
	}}
}

func (e *Engine) RuntimeStatus() RuntimeStatus {
	return RuntimeStatus{
		KVEnabled: e.cfg.KVEnabled,
		LLM:       e.cfg.LLM.Status(""),
	}
}

func (e *Engine) RuntimeStatusWithConfigPath(configPath string) RuntimeStatus {
	return RuntimeStatus{
		KVEnabled: e.cfg.KVEnabled,
		LLM:       e.cfg.LLM.Status(configPath),
	}
}

func (e *Engine) UpdateLLMConfig(cfg llm.Config) {
	e.mu.Lock()
	defer e.mu.Unlock()
	e.cfg.LLM = cfg
	e.reactor = reactor.NewRunner(tools.NewRegistry(cfg))
}

func (e *Engine) ResolveApproval(id string, approve bool) error {
	e.mu.Lock()
	defer e.mu.Unlock()

	approval, ok := e.approvals[id]
	if !ok {
		return fmt.Errorf("approval not found")
	}
	if approval.Status != "pending" {
		return fmt.Errorf("approval already resolved")
	}

	approval.Status = map[bool]string{true: "approved", false: "rejected"}[approve]
	instance := e.instances[approval.WorkflowID]
	nodeIndex := findNodeIndex(instance.Nodes, approval.NodeID)
	if nodeIndex < 0 {
		return nil
	}

	if approve {
		instance.Nodes[nodeIndex].State = NodeDone
		instance.State = StateRunning
		return nil
	}

	instance.Nodes[nodeIndex].State = NodeFailed
	instance.Nodes[nodeIndex].Error = "approval rejected"
	instance.State = StateFailed
	instance.CompletedAt = time.Now().UnixMilli()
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
		if index < 0 {
			e.mu.Unlock()
			continue
		}
		instance.Nodes[index].State = NodeRunning
		e.mu.Unlock()

		switch node.Type {
		case workflow.NodeTask:
			if err := e.executeTask(instanceID, node); err != nil {
				e.failNode(instanceID, index, err)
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

	e.completeIfRunning(instanceID)
}

func (e *Engine) ContinueApprovedWorkflows() {
	e.mu.Lock()
	instances := make([]struct {
		id  string
		def workflow.Definition
	}, 0)
	for id, instance := range e.instances {
		if instance.State == StateRunning {
			instances = append(instances, struct {
				id  string
				def workflow.Definition
			}{
				id:  id,
				def: e.defs[id],
			})
		}
	}
	e.mu.Unlock()

	for _, item := range instances {
		go e.resume(item.def, item.id)
	}
}

func (e *Engine) resume(def workflow.Definition, instanceID string) {
	approvalPassed := false

	for _, node := range def.Nodes {
		e.mu.Lock()
		instance := e.instances[instanceID]
		index := findNodeIndex(instance.Nodes, node.ID)
		if index < 0 {
			e.mu.Unlock()
			continue
		}
		state := instance.Nodes[index].State
		e.mu.Unlock()

		if state == NodeDone {
			if node.Type == workflow.NodeApproval {
				approvalPassed = true
			}
			continue
		}

		if node.Type == workflow.NodeApproval {
			if approvalPassed {
				continue
			}
			return
		}

		e.mu.Lock()
		resumeInstance := e.instances[instanceID]
		resumeIndex := findNodeIndex(resumeInstance.Nodes, node.ID)
		if resumeIndex < 0 {
			e.mu.Unlock()
			continue
		}
		resumeInstance.Nodes[resumeIndex].State = NodeRunning
		e.mu.Unlock()

		if err := e.executeTask(instanceID, node); err != nil {
			e.failNode(instanceID, resumeIndex, err)
			return
		}

		e.mu.Lock()
		e.instances[instanceID].Nodes[resumeIndex].State = NodeDone
		e.mu.Unlock()
	}

	e.completeIfRunning(instanceID)
}

func (e *Engine) executeTask(instanceID string, node workflow.Node) error {
	e.mu.Lock()
	instance := e.instances[instanceID]
	e.mu.Unlock()

	switch node.Action {
	case "react_ingest":
		return e.runReAct(instance, reactor.Step{
			Thought: "先获取并结构化本次作业要求，作为后续规划输入。",
			Tool:    "ingest_assignment",
			Input:   node.Value,
		})
	case "react_analyze":
		return e.runReAct(instance, reactor.Step{
			Thought: "由需求分析 Agent 提取交付物、约束和验收标准。",
			Tool:    "analyze_assignment",
		})
	case "react_style":
		return e.runReAct(instance, reactor.Step{
			Thought: "由风格分析 Agent 提炼工作区中过往作业的结构和表达习惯。",
			Tool:    "profile_assignment_style",
		})
	case "react_plan":
		return e.runReAct(instance, reactor.Step{
			Thought: "先理解作业目标，并形成一份可执行计划。",
			Tool:    "plan_assignment",
			Input:   node.Value,
		})
	case "react_research":
		return e.runReAct(instance, reactor.Step{
			Thought: "由调研 Agent 获取并整理完成作业所需的背景信息和证据。",
			Tool:    "research_assignment",
		})
	case "react_execute":
		return e.runReAct(instance, reactor.Step{
			Thought: "由执行 Agent 基于需求、计划和调研材料形成作业解答或实现产物。",
			Tool:    "execute_assignment",
		})
	case "react_report":
		return e.runReAct(instance, reactor.Step{
			Thought: "根据已有计划生成报告草稿和可导出的文档产物。",
			Tool:    "draft_report",
		})
	case "react_review":
		return e.runReAct(instance, reactor.Step{
			Thought: "对报告草稿进行审核，确认结构与结果是否完整。",
			Tool:    "review_report",
		})
	case "react_revise":
		return e.runReAct(instance, reactor.Step{
			Thought: "由修订 Agent 根据质量审核意见完善最终报告。",
			Tool:    "revise_report",
		})
	case "react_archive":
		return e.runReAct(instance, reactor.Step{
			Thought: "将目标、结果和审核结论归档为长期记忆记录。",
			Tool:    "archive_memory",
		})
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

func (e *Engine) runReAct(instance *WorkflowInstance, step reactor.Step) error {
	transcript := memory.Transcript{}
	if current, ok := instance.Context["reactTranscript"].([]string); ok {
		transcript.Entries = append(transcript.Entries, current...)
	}

	if err := e.reactor.Run(instance.Context, step, &transcript); err != nil {
		e.mu.Lock()
		instance.Context["reactTranscript"] = append([]string(nil), transcript.Entries...)
		e.mu.Unlock()
		return err
	}

	e.mu.Lock()
	instance.Context["reactTranscript"] = append([]string(nil), transcript.Entries...)
	e.mu.Unlock()
	return nil
}

func (e *Engine) failNode(instanceID string, index int, err error) {
	e.mu.Lock()
	defer e.mu.Unlock()

	instance := e.instances[instanceID]
	if instance == nil || index < 0 || index >= len(instance.Nodes) {
		return
	}
	instance.Nodes[index].State = NodeFailed
	instance.Nodes[index].Error = err.Error()
	instance.State = StateFailed
	instance.CompletedAt = time.Now().UnixMilli()
}

func (e *Engine) completeIfRunning(instanceID string) {
	e.mu.Lock()
	defer e.mu.Unlock()

	instance := e.instances[instanceID]
	if instance != nil && instance.State == StateRunning {
		instance.State = StateCompleted
		instance.CompletedAt = time.Now().UnixMilli()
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
