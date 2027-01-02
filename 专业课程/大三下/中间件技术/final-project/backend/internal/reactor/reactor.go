package reactor

import (
	"fmt"

	"final-project/backend/internal/memory"
	"final-project/backend/internal/tools"
)

type Step struct {
	Thought string
	Tool    string
	Input   string
}

type Runner struct {
	tools *tools.Registry
}

func NewRunner(registry *tools.Registry) *Runner {
	return &Runner{tools: registry}
}

func (r *Runner) Run(ctx map[string]any, step Step, transcript *memory.Transcript) error {
	transcript.Add("thought: " + step.Thought)
	transcript.Add("action: " + step.Tool)

	result, err := r.tools.Run(step.Tool, tools.Context(ctx), step.Input)
	if err != nil {
		transcript.Add("observation: error=" + err.Error())
		return err
	}
	for key, value := range result.Updates {
		ctx[key] = value
	}
	transcript.Add(fmt.Sprintf("observation: %s", result.Output))
	return nil
}
