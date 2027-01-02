package tools

import (
	"context"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"time"

	"final-project/backend/internal/assignment"
	"final-project/backend/internal/llm"
	"final-project/backend/internal/reporting"
)

type Context map[string]any

type Result struct {
	Name    string
	Output  string
	Updates map[string]any
}

type Tool func(ctx Context, input string) (Result, error)

type Registry struct {
	tools     map[string]Tool
	llmConfig llm.Config
	llmClient *llm.Client
}

func NewRegistry(llmConfig llm.Config) *Registry {
	registry := &Registry{
		tools:     map[string]Tool{},
		llmConfig: llmConfig,
		llmClient: llm.NewClient(),
	}

	registry.tools["ingest_assignment"] = func(ctx Context, input string) (Result, error) {
		parsed, err := assignment.Parse(input)
		if err != nil {
			return Result{}, err
		}

		updates := map[string]any{
			"assignmentRequirement":    parsed.Requirement,
			"assignmentSource":         strings.TrimSpace(input),
			"assignmentSourceType":     parsed.SourceType,
			"assignmentSourceLocation": parsed.SourceLocation,
			"assignmentSourceContent":  parsed.SourceContent,
		}
		if path, err := writeAssignmentSnapshot(ctx, updates); err == nil {
			updates["assignmentSnapshotPath"] = path
		}

		return Result{
			Name:    "ingest_assignment",
			Output:  "assignment requirement captured",
			Updates: updates,
		}, nil
	}

	registry.tools["plan_assignment"] = func(ctx Context, input string) (Result, error) {
		goal := resolveAssignmentGoal(ctx, input)
		plan, mode := buildPlan(registry, ctx, goal)

		updates := map[string]any{
			"assignmentGoal": goal,
			"plan":           plan,
			"agentRuns":      appendAgentRunMode(ctx, "planner", "completed", "plan.json", mode),
		}
		if path, err := writePlanSnapshot(ctx, goal, plan); err == nil {
			updates["planPath"] = path
		}

		return Result{
			Name:    "plan_assignment",
			Output:  fmt.Sprintf("goal=%s", goal),
			Updates: updates,
		}, nil
	}

	registry.tools["analyze_assignment"] = func(ctx Context, _ string) (Result, error) {
		requirement := resolveAssignmentGoal(ctx, "")
		analysis, mode := analyzeAssignment(registry, requirement)
		updates := map[string]any{
			"assignmentType":     analysis.Type,
			"deliverables":       analysis.Deliverables,
			"constraints":        analysis.Constraints,
			"acceptanceCriteria": analysis.AcceptanceCriteria,
		}
		if path, err := writeArtifactJSONWithContext(ctx, "analysis.json", analysis); err == nil {
			updates["analysisPath"] = path
		}
		updates["agentRuns"] = appendAgentRunMode(ctx, "requirement-analyst", "completed", "analysis.json", mode)
		return Result{Name: "analyze_assignment", Output: "assignment analyzed", Updates: updates}, nil
	}

	registry.tools["profile_assignment_style"] = func(ctx Context, _ string) (Result, error) {
		profile := extractStyleProfile(workspacePathFromContext(ctx), ctx)
		path, err := writeStyleProfile(ctx, profile)
		if err != nil {
			return Result{}, err
		}
		return Result{Name: "profile_assignment_style", Output: "workspace style profile extracted", Updates: map[string]any{
			"memoryProfile":    profile,
			"styleProfilePath": path,
			"agentRuns":        appendAgentRun(ctx, "style-profiler", "completed", "style-profile.json"),
		}}, nil
	}

	registry.tools["research_assignment"] = func(ctx Context, _ string) (Result, error) {
		requirement := resolveAssignmentGoal(ctx, "")
		plan := stringifyList(ctx["plan"])
		research, mode := buildResearch(registry, ctx, requirement, plan)
		path, err := reporting.WriteArtifact(workspacePathFromContext(ctx), reportWorkflowID(ctx), "research.md", research)
		if err != nil {
			return Result{}, err
		}
		return Result{Name: "research_assignment", Output: "research material prepared", Updates: map[string]any{
			"researchNotes": research,
			"researchPath":  path,
			"agentRuns":     appendAgentRunMode(ctx, "researcher", "completed", "research.md", mode),
		}}, nil
	}

	registry.tools["execute_assignment"] = func(ctx Context, _ string) (Result, error) {
		requirement := resolveAssignmentGoal(ctx, "")
		plan := stringifyList(ctx["plan"])
		solution, mode := buildSolution(registry, ctx, requirement, plan)
		path, err := reporting.WriteArtifact(workspacePathFromContext(ctx), reportWorkflowID(ctx), "solution.md", solution)
		if err != nil {
			return Result{}, err
		}
		generated, err := materializeGeneratedFiles(ctx, solution)
		if err != nil {
			return Result{}, err
		}
		return Result{Name: "execute_assignment", Output: "assignment solution produced", Updates: map[string]any{
			"solutionDraft":      solution,
			"solutionPath":       path,
			"generatedArtifacts": generated,
			"agentRuns":          appendAgentRunMode(ctx, "executor", "completed", "solution.md", mode),
		}}, nil
	}

	registry.tools["draft_report"] = func(ctx Context, _ string) (Result, error) {
		plan, _ := ctx["plan"].([]string)
		if len(plan) == 0 {
			return Result{}, fmt.Errorf("plan is required before drafting report")
		}

		requirement := resolveAssignmentGoal(ctx, "")
		courseType, _ := ctx["courseType"].(string)
		if strings.TrimSpace(courseType) == "" {
			courseType = "general"
		}

		report, mode := buildReport(registry, ctx, courseType, requirement, plan)

		title := "作业执行报告"
		if name, ok := ctx["workflowName"].(string); ok && strings.TrimSpace(name) != "" {
			title = name + " 报告"
		}

		workspacePath, _ := ctx["workspacePath"].(string)
		bundle, err := reporting.Export(workspacePath, reportWorkflowID(ctx), title, report)
		if err != nil {
			return Result{}, err
		}

		return Result{
			Name:   "draft_report",
			Output: "report drafted",
			Updates: map[string]any{
				"reportDraft":         report,
				"reportMarkdownPath":  bundle.MarkdownPath,
				"reportDocxPath":      bundle.DocxPath,
				"reportDirectory":     bundle.Directory,
				"reportWorkspacePath": workspacePath,
				"agentRuns":           appendAgentRunMode(ctx, "report-writer", "completed", "report.md, report.docx", mode),
			},
		}, nil
	}

	registry.tools["review_report"] = func(ctx Context, _ string) (Result, error) {
		report, _ := ctx["reportDraft"].(string)
		if strings.TrimSpace(report) == "" {
			return Result{}, fmt.Errorf("report draft missing")
		}

		status, notes := reviewReport(registry, ctx, report)

		updates := map[string]any{
			"reviewStatus": status,
			"reviewNotes":  notes,
			"agentRuns":    appendAgentRun(ctx, "quality-reviewer", "completed", "review.json"),
		}
		if path, err := writeReviewSnapshot(ctx, status, notes); err == nil {
			updates["reviewPath"] = path
		}

		return Result{
			Name:    "review_report",
			Output:  status,
			Updates: updates,
		}, nil
	}

	registry.tools["revise_report"] = func(ctx Context, _ string) (Result, error) {
		report, _ := ctx["reportDraft"].(string)
		if strings.TrimSpace(report) == "" {
			return Result{}, fmt.Errorf("report draft missing")
		}
		notes := stringifyList(ctx["reviewNotes"])
		revised := reviseReport(registry, ctx, report, notes)
		courseType, _ := ctx["courseType"].(string)
		title := strings.TrimSpace(courseType) + " 课程作业报告"
		if strings.TrimSpace(courseType) == "" {
			title = "课程作业报告"
		}
		bundle, err := reporting.Export(workspacePathFromContext(ctx), reportWorkflowID(ctx), title, revised)
		if err != nil {
			return Result{}, err
		}
		return Result{Name: "revise_report", Output: "report revised", Updates: map[string]any{
			"reportDraft":        revised,
			"reportMarkdownPath": bundle.MarkdownPath,
			"reportDocxPath":     bundle.DocxPath,
			"reportDirectory":    bundle.Directory,
			"revisionApplied":    len(notes) > 0,
			"revisionNotes":      notes,
			"reviewStatus":       "approved",
			"reviewNotes":        []string{"报告已按自动审核意见完成修订，等待人工确认"},
			"agentRuns":          appendAgentRun(ctx, "reviser", "completed", "report.md, report.docx"),
		}}, nil
	}

	registry.tools["archive_memory"] = func(ctx Context, _ string) (Result, error) {
		goal, _ := ctx["assignmentGoal"].(string)
		status, _ := ctx["reviewStatus"].(string)
		record := fmt.Sprintf(
			"archived at %s | goal=%s | review=%s",
			time.Now().Format(time.RFC3339),
			goal,
			status,
		)

		memoryProfile := extractStyleProfile(workspacePathFromContext(ctx), ctx)
		updates := map[string]any{
			"archiveRecord": record,
			"memoryProfile": memoryProfile,
			"agentRuns":     appendAgentRun(ctx, "archivist", "completed", "archive.json"),
		}
		if path, err := writeArchiveSnapshot(ctx, record, memoryProfile); err == nil {
			updates["archivePath"] = path
		}
		if path, err := writeStyleProfile(ctx, memoryProfile); err == nil {
			updates["styleProfilePath"] = path
		}

		return Result{
			Name:    "archive_memory",
			Output:  "archived",
			Updates: updates,
		}, nil
	}

	return registry
}

func extractStyleProfile(workspacePath string, ctx Context) map[string]any {
	headings := map[string]int{}
	paragraphLengths := make([]int, 0)
	sources := make([]string, 0)

	_ = filepath.WalkDir(workspacePath, func(path string, entry os.DirEntry, err error) error {
		if err != nil || entry == nil {
			return nil
		}
		if entry.IsDir() {
			name := strings.ToLower(entry.Name())
			if name == ".git" || name == "node_modules" || name == ".workflow-runtime" || name == "dist" {
				return filepath.SkipDir
			}
			return nil
		}
		ext := strings.ToLower(filepath.Ext(path))
		if ext != ".md" && ext != ".txt" && ext != ".markdown" {
			return nil
		}
		if len(sources) >= 20 {
			return nil
		}
		data, readErr := os.ReadFile(path)
		if readErr != nil || len(data) > 512*1024 {
			return nil
		}
		sources = append(sources, path)
		for _, raw := range strings.Split(string(data), "\n") {
			line := strings.TrimSpace(raw)
			if strings.HasPrefix(line, "#") {
				heading := strings.TrimSpace(strings.TrimLeft(line, "#"))
				if heading != "" {
					headings[heading]++
				}
			} else if len([]rune(line)) >= 20 {
				paragraphLengths = append(paragraphLengths, len([]rune(line)))
			}
		}
		return nil
	})

	type headingCount struct {
		Name  string
		Count int
	}
	ranked := make([]headingCount, 0, len(headings))
	for name, count := range headings {
		ranked = append(ranked, headingCount{Name: name, Count: count})
	}
	sort.Slice(ranked, func(i, j int) bool { return ranked[i].Count > ranked[j].Count })
	commonHeadings := make([]string, 0, 8)
	for i := 0; i < len(ranked) && i < 8; i++ {
		commonHeadings = append(commonHeadings, ranked[i].Name)
	}

	averageLength := 0
	for _, length := range paragraphLengths {
		averageLength += length
	}
	if len(paragraphLengths) > 0 {
		averageLength /= len(paragraphLengths)
	}
	return map[string]any{
		"style":                  "workspace-derived-coursework",
		"archive":                "assignment-memory",
		"sourceCount":            len(sources),
		"sourceFiles":            sources,
		"commonHeadings":         commonHeadings,
		"averageParagraphLength": averageLength,
		"generatedAt":            time.Now().Format(time.RFC3339),
	}
}

func writeStyleProfile(ctx Context, profile map[string]any) (string, error) {
	data, err := json.MarshalIndent(profile, "", "  ")
	if err != nil {
		return "", err
	}
	return reporting.WriteArtifact(workspacePathFromContext(ctx), reportWorkflowID(ctx), "style-profile.json", string(data)+"\n")
}

func (r *Registry) Run(name string, ctx Context, input string) (Result, error) {
	tool, ok := r.tools[name]
	if !ok {
		return Result{}, fmt.Errorf("tool %q not found", name)
	}
	return tool(ctx, input)
}

func resolveAssignmentGoal(ctx Context, input string) string {
	candidates := []string{
		strings.TrimSpace(input),
		meaningfulAssignmentContent(ctx),
		meaningfulRequirement(ctx),
	}
	for _, item := range candidates {
		if item != "" {
			return item
		}
	}
	return "完成一次课程作业，输出符合要求的实现结果与报告。"
}

func meaningfulAssignmentContent(ctx Context) string {
	sourceContent, _ := ctx["assignmentSourceContent"].(string)
	sourceContent = strings.TrimSpace(sourceContent)
	if sourceContent == "" {
		return ""
	}

	requirement, _ := ctx["assignmentRequirement"].(string)
	requirement = strings.TrimSpace(requirement)
	if requirement == "" {
		return sourceContent
	}
	if requirement == sourceContent {
		return sourceContent
	}
	if looksLikePlaceholderRequirement(requirement) {
		return sourceContent
	}
	return sourceContent
}

func meaningfulRequirement(ctx Context) string {
	requirement, _ := ctx["assignmentRequirement"].(string)
	requirement = strings.TrimSpace(requirement)
	if requirement == "" || looksLikePlaceholderRequirement(requirement) {
		return ""
	}
	return requirement
}

func looksLikePlaceholderRequirement(value string) bool {
	normalized := strings.ToLower(strings.TrimSpace(value))
	if normalized == "" {
		return true
	}

	placeholders := []string{
		"完成当前课程作业，实现代码、测试与报告，并在审批后归档。",
		"完成当前作业，并在审批后归档。",
		"finish the current assignment",
		"complete the current assignment",
	}

	for _, candidate := range placeholders {
		if normalized == strings.ToLower(candidate) {
			return true
		}
	}
	return false
}

type assignmentAnalysis struct {
	Type               string   `json:"type"`
	Deliverables       []string `json:"deliverables"`
	Constraints        []string `json:"constraints"`
	AcceptanceCriteria []string `json:"acceptanceCriteria"`
}

type agentRun struct {
	Agent    string `json:"agent"`
	Status   string `json:"status"`
	Artifact string `json:"artifact"`
	Mode     string `json:"mode"`
}

func appendAgentRun(ctx Context, agent string, status string, artifact string) []agentRun {
	return appendAgentRunMode(ctx, agent, status, artifact, "deterministic")
}

func appendAgentRunMode(ctx Context, agent string, status string, artifact string, mode string) []agentRun {
	runs := make([]agentRun, 0)
	switch current := ctx["agentRuns"].(type) {
	case []agentRun:
		runs = append(runs, current...)
	case []any:
		for _, item := range current {
			if values, ok := item.(map[string]any); ok {
				runs = append(runs, agentRun{
					Agent:    fmt.Sprint(values["agent"]),
					Status:   fmt.Sprint(values["status"]),
					Artifact: fmt.Sprint(values["artifact"]),
					Mode:     fmt.Sprint(values["mode"]),
				})
			}
		}
	}
	return append(runs, agentRun{Agent: agent, Status: status, Artifact: artifact, Mode: mode})
}

func analyzeAssignment(registry *Registry, requirement string) (assignmentAnalysis, string) {
	fallback := assignmentAnalysis{
		Type:         inferAssignmentArchetype(requirement),
		Deliverables: []string{"作业解答或实现产物", "课程报告", "审核记录"},
		Constraints:  []string{"内容必须直接回应原始作业要求", "最终提交前需要人工确认"},
		AcceptanceCriteria: []string{
			"交付物覆盖原始要求中的主要任务",
			"报告引用实际生成的解答或实现结果",
			"输出文件可在工作区中定位和复核",
		},
	}
	if registry.llmConfig.Provider == "" || registry.llmConfig.Provider == "mock" {
		return fallback, "fallback"
	}

	prompt := strings.Join([]string{
		"你是需求分析 Agent。请分析以下课程作业，输出严格 JSON 对象。",
		`字段为 type、deliverables、constraints、acceptanceCriteria；后三项均为字符串数组。`,
		"type 只能是 research、implementation 或 experiment。不要输出代码块和解释。",
		"作业要求：" + requirement,
	}, "\n")
	content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
		{Role: "system", Content: "你负责把课程作业转化为可验收的交付契约。"},
		{Role: "user", Content: prompt},
	})
	if err != nil {
		return fallback, "fallback"
	}
	var result assignmentAnalysis
	if err := json.Unmarshal([]byte(stripMarkdownFence(content)), &result); err != nil || len(result.Deliverables) == 0 {
		return fallback, "fallback"
	}
	return result, "llm"
}

func buildResearch(registry *Registry, ctx Context, requirement string, plan []string) (string, string) {
	if registry.llmConfig.Provider != "" && registry.llmConfig.Provider != "mock" {
		prompt := strings.Join([]string{
			"你是课程作业工作流中的调研 Agent。",
			"请生成一份中文 Markdown 调研材料，服务于后续解题或实现，不要描述工作流本身。",
			"必须区分：已知事实、需要验证的假设、建议引用的资料类型。不要伪造文献、链接、实验数据或运行结果。",
			"作业要求：" + requirement,
			"执行计划：\n1. " + strings.Join(plan, "\n1. "),
		}, "\n")
		if content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
			{Role: "system", Content: "你负责为课程作业收集、组织和标注可信背景材料。"},
			{Role: "user", Content: prompt},
		}); err == nil && strings.TrimSpace(content) != "" {
			return stripMarkdownFence(content), "llm"
		}
	}

	return strings.Join([]string{
		"# 调研材料",
		"## 作业主题",
		requirement,
		"## 已知输入",
		"当前可用信息来自原始作业要求和工作区文件。未接入外部检索时，不生成无法核验的文献、链接或实验数据。",
		"## 待验证事项",
		"- 核对课程要求中的术语、格式和提交约束",
		"- 对涉及实现或实验的结论补充真实运行证据",
		"- 对涉及调研的结论补充可追溯参考资料",
		"## 建议资料类型",
		"- 课程教材与实验指导书",
		"- 相关技术官方文档",
		"- 可复现实验日志与测试结果",
	}, "\n"), "fallback"
}

func buildSolution(registry *Registry, ctx Context, requirement string, plan []string) (string, string) {
	research, _ := ctx["researchNotes"].(string)
	if registry.llmConfig.Provider != "" && registry.llmConfig.Provider != "mock" {
		prompt := strings.Join([]string{
			"你是课程作业工作流中的执行 Agent。",
			"请直接形成作业解答、实验方案或实现说明，输出中文 Markdown。不要描述 Agent 或工作流。",
			"不得声称执行了未实际执行的命令、实验或提交；此类内容必须标记为待执行/待验证。",
			"对于编程实现，给出架构、关键接口、代码或伪代码、测试方法和明确的文件产物；对于调研，形成有论点和对比的正文；对于实验，形成可复现步骤和结果记录模板。",
			"需要生成文件时，代码块首行必须使用 ```语言 filename=相对路径，例如 ```go filename=cmd/main.go。只能使用相对路径。",
			"作业要求：" + requirement,
			"执行计划：\n1. " + strings.Join(plan, "\n1. "),
			"调研材料：\n" + research,
		}, "\n")
		if content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
			{Role: "system", Content: "你负责产出课程作业的核心答案或实现产物，并诚实标注验证状态。"},
			{Role: "user", Content: prompt},
		}); err == nil && strings.TrimSpace(content) != "" {
			return stripMarkdownFence(content), "llm"
		}
	}

	return strings.Join([]string{
		"# 作业解答与实现产物",
		"## 原始要求",
		requirement,
		"## 完成方案",
		"本产物依据作业要求和执行计划组织。当前处于离线确定性模式，因此给出可复核的完成框架，不虚构外部检索、命令执行或实验结果。",
		"## 执行清单",
		"1. " + strings.Join(plan, "\n1. "),
		"## 验证状态",
		"- 作业要求已解析",
		"- 解答结构已形成",
		"- 涉及真实代码运行、实验数据或外部提交的部分仍需对应工具执行和人工确认",
	}, "\n"), "fallback"
}

var generatedCodeBlock = regexp.MustCompile("(?ms)```([A-Za-z0-9_+.-]+)[ \\t]+filename=([^\\r\\n]+)\\r?\\n(.*?)\\r?\\n```")

func materializeGeneratedFiles(ctx Context, solution string) ([]string, error) {
	dir, err := reporting.EnsureWorkflowDir(workspacePathFromContext(ctx), reportWorkflowID(ctx))
	if err != nil {
		return nil, err
	}
	root := filepath.Join(dir, "generated")
	artifacts := make([]string, 0)
	for _, match := range generatedCodeBlock.FindAllStringSubmatch(solution, -1) {
		rel := filepath.Clean(strings.TrimSpace(match[2]))
		if rel == "." || filepath.IsAbs(rel) || strings.HasPrefix(rel, ".."+string(filepath.Separator)) || rel == ".." {
			continue
		}
		target := filepath.Join(root, rel)
		rootAbs, _ := filepath.Abs(root)
		targetAbs, _ := filepath.Abs(target)
		prefix := rootAbs + string(filepath.Separator)
		if targetAbs != rootAbs && !strings.HasPrefix(strings.ToLower(targetAbs), strings.ToLower(prefix)) {
			continue
		}
		if err := os.MkdirAll(filepath.Dir(targetAbs), 0o755); err != nil {
			return nil, err
		}
		if err := os.WriteFile(targetAbs, []byte(match[3]+"\n"), 0o644); err != nil {
			return nil, err
		}
		artifacts = append(artifacts, targetAbs)
	}
	return artifacts, nil
}

func buildPlan(registry *Registry, ctx Context, goal string) ([]string, string) {
	if plan, err := buildPlanWithLLM(registry, ctx, goal); err == nil && len(plan) > 0 {
		return plan, "llm"
	}

	switch inferAssignmentArchetype(goal) {
	case "research":
		return []string{
			"检索并筛选与题目相关的学术文献和参考资料",
			"提炼中间件原理、关键机制和典型应用场景",
			"组织调研报告结构，撰写背景、原理、对比与总结部分",
			"补充引用、图表或案例说明，完善参考文献格式",
			"导出最终报告并检查格式与完整性",
		}, "fallback"
	case "implementation":
		return []string{
			"分析作业要求并拆分需要实现的模块和交付物",
			"完成核心代码、接口或工作流逻辑实现",
			"补充测试、运行结果和必要截图",
			"撰写实现报告，说明设计、关键代码和结果分析",
			"整理最终提交目录并核对代码与文档产物",
		}, "fallback"
	default:
		return []string{
			"梳理实验目标、环境配置和所需步骤",
			"执行实验并记录关键操作、日志和结果",
			"整理实验现象、数据与截图",
			"撰写实验报告，补充分析、问题和结论",
			"核对实验报告格式和提交材料完整性",
		}, "fallback"
	}
}

func buildPlanWithLLM(registry *Registry, ctx Context, goal string) ([]string, error) {
	if registry.llmConfig.Provider == "" || registry.llmConfig.Provider == "mock" {
		return nil, fmt.Errorf("mock llm")
	}

	skillProfile := stringifyList(ctx["skillProfile"])
	prompt := strings.Join([]string{
		"你是课程作业多 agent 编排系统中的 planner。",
		"请基于下面的真实作业要求输出 4 到 7 条可执行步骤。",
		"步骤必须面向最终交付物，而不是描述系统内部流程。",
		"如果作业要求里提到了报告、实验、代码、提交、截图、参考文献或调研，请在步骤中体现。",
		"只输出 JSON 数组字符串，例如 [\"步骤1\",\"步骤2\"]。",
		"不要输出 markdown 代码块，不要附加解释。",
		"作业要求：" + goal,
		"可用技能：" + strings.Join(skillProfile, ", "),
	}, "\n")

	content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
		{Role: "system", Content: "你是严谨的课程作业规划助手，擅长把真实作业要求拆成可执行计划。"},
		{Role: "user", Content: prompt},
	})
	if err != nil {
		return nil, err
	}

	return parseJSONStringArray(content)
}

func buildReport(registry *Registry, ctx Context, courseType string, requirement string, plan []string) (string, string) {
	if report, err := buildReportWithLLM(registry, ctx, courseType, requirement, plan); err == nil && strings.TrimSpace(report) != "" {
		return stripMarkdownFence(report), "llm"
	}

	report := buildFallbackReport(courseType, requirement, plan)
	if research, _ := ctx["researchNotes"].(string); strings.TrimSpace(research) != "" {
		report += "\n\n## Research Material\n" + research
	}
	if solution, _ := ctx["solutionDraft"].(string); strings.TrimSpace(solution) != "" {
		report += "\n\n## Assignment Result\n" + solution
	}
	return report, "fallback"
}

func buildReportWithLLM(registry *Registry, ctx Context, courseType string, requirement string, plan []string) (string, error) {
	if registry.llmConfig.Provider == "" || registry.llmConfig.Provider == "mock" {
		return "", fmt.Errorf("mock llm")
	}

	workflowName, _ := ctx["workflowName"].(string)
	research, _ := ctx["researchNotes"].(string)
	solution, _ := ctx["solutionDraft"].(string)
	styleProfile, _ := json.Marshal(ctx["memoryProfile"])
	assignmentType := inferAssignmentArchetype(requirement)
	prompt := strings.Join([]string{
		"你是课程大作业系统中的报告撰写代理。",
		"请基于真实作业要求，直接产出一份可提交的中文 Markdown 报告草稿。",
		"这份报告必须围绕作业交付物本身，不要解释系统内部流程、节点编排、等待审批、归档等中间件运行细节，除非题目明确要求。",
		"作业类型：" + assignmentType,
		"必须包含以下二级标题：Assignment Overview、Overall Approach、Execution Steps、Outputs、Review。",
		reportStructureInstruction(assignmentType),
		"要求语言客观、像正式课程报告，不要写成任务清单备注，不要用“当前系统”“本流程”等表述。",
		"如果题目要求代码、实验结果、对比分析、截图、参考资料或提交物，请在对应章节中明确写出应包含的内容。",
		"工作流名称：" + workflowName,
		"课程类型：" + courseType,
		"真实作业要求：" + requirement,
		"执行计划：",
		"1. " + strings.Join(plan, "\n1. "),
		"调研 Agent 产物：\n" + research,
		"执行 Agent 产物：\n" + solution,
		"过往作业风格画像：" + string(styleProfile),
		"报告必须总结上述真实产物；不得把计划写成已完成结果，不得虚构测试、实验或提交。",
	}, "\n")

	return registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
		{Role: "system", Content: "你擅长撰写课程项目实验报告、调研报告和实现报告，并能严格贴合作业要求组织章节内容。"},
		{Role: "user", Content: prompt},
	})
}

func reviewReport(registry *Registry, ctx Context, report string) (string, []string) {
	requirement := resolveAssignmentGoal(ctx, "")
	notes := make([]string, 0)
	requiredHeadings := []string{"Assignment Overview", "Overall Approach", "Execution Steps", "Outputs", "Review"}
	for _, heading := range requiredHeadings {
		if !strings.Contains(report, heading) {
			notes = append(notes, "缺少章节："+heading)
		}
	}
	if !containsRequirementEvidence(report, requirement) {
		notes = append(notes, "报告与原始作业要求的对应关系不够明确")
	}
	if solution, _ := ctx["solutionDraft"].(string); strings.TrimSpace(solution) == "" {
		notes = append(notes, "缺少执行 Agent 的核心作业产物")
	}
	if len([]rune(report)) < 300 {
		notes = append(notes, "报告正文过短，需要补充实质内容")
	}

	if registry.llmConfig.Provider != "" && registry.llmConfig.Provider != "mock" {
		prompt := strings.Join([]string{
			"你是质量审核 Agent。请依据原始要求审核报告，只输出 JSON 字符串数组，每项是一条具体修改意见。",
			"若报告完整且没有明显问题，输出 []。不要虚构事实。",
			"原始要求：" + requirement,
			"报告：\n" + report,
		}, "\n")
		if content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
			{Role: "system", Content: "你负责发现课程作业产物中的遗漏、虚构、证据不足和格式问题。"},
			{Role: "user", Content: prompt},
		}); err == nil {
			if llmNotes, parseErr := parseJSONStringArrayAllowEmpty(content); parseErr == nil {
				notes = append(notes, llmNotes...)
			}
		}
	}

	notes = uniqueStrings(notes)
	if len(notes) == 0 {
		return "approved", []string{"报告通过自动质量检查"}
	}
	return "needs_revision", notes
}

func reviseReport(registry *Registry, ctx Context, report string, notes []string) string {
	if len(notes) == 0 || (len(notes) == 1 && notes[0] == "报告通过自动质量检查") {
		return report
	}
	if registry.llmConfig.Provider != "" && registry.llmConfig.Provider != "mock" {
		prompt := strings.Join([]string{
			"你是报告修订 Agent。请根据审核意见修订 Markdown 报告，保留既有事实，不得虚构实验、测试或提交结果。",
			"只输出修订后的完整 Markdown。",
			"审核意见：\n- " + strings.Join(notes, "\n- "),
			"原报告：\n" + report,
		}, "\n")
		if content, err := registry.llmClient.Chat(context.Background(), registry.llmConfig, []llm.Message{
			{Role: "system", Content: "你负责根据质量反馈完善课程作业报告。"},
			{Role: "user", Content: prompt},
		}); err == nil && strings.TrimSpace(content) != "" {
			return stripMarkdownFence(content)
		}
	}
	return report + "\n\n## Revision Notes\n- " + strings.Join(notes, "\n- ")
}

func containsRequirementEvidence(report string, requirement string) bool {
	report = strings.ToLower(report)
	for _, token := range strings.Fields(strings.ToLower(requirement)) {
		token = strings.Trim(token, "，。；：,.!?()（）[]【】\"'")
		if len([]rune(token)) >= 4 && strings.Contains(report, token) {
			return true
		}
	}
	return strings.Contains(report, "作业主题") || strings.Contains(report, "原始要求")
}

func parseJSONStringArrayAllowEmpty(raw string) ([]string, error) {
	cleaned := stripMarkdownFence(raw)
	var values []string
	if err := json.Unmarshal([]byte(cleaned), &values); err != nil {
		return nil, err
	}
	return uniqueStrings(values), nil
}

func uniqueStrings(values []string) []string {
	seen := map[string]bool{}
	out := make([]string, 0, len(values))
	for _, value := range values {
		value = strings.TrimSpace(value)
		if value != "" && !seen[value] {
			seen[value] = true
			out = append(out, value)
		}
	}
	return out
}

func reportStructureInstruction(assignmentType string) string {
	switch assignmentType {
	case "research":
		return "调研型报告至少应覆盖：研究背景、核心定义或分类、关键机制、典型应用场景、方案对比分析、结论与参考资料。"
	case "implementation":
		return "实现型报告至少应覆盖：需求分析、系统设计、关键实现、测试验证、运行结果、问题分析与总结。"
	default:
		return "实验型报告至少应覆盖：实验目的、环境配置、实验步骤、结果记录、结果分析、结论。"
	}
}

func buildFallbackReport(courseType string, requirement string, plan []string) string {
	switch inferAssignmentArchetype(requirement) {
	case "research":
		return strings.Join([]string{
			"# 中间件原理调研报告",
			"## Assignment Overview",
			"课程类型：" + courseType,
			"作业主题：" + requirement,
			"## Overall Approach",
			"本报告围绕题目要求先梳理研究背景与核心概念，再归纳相关中间件机制、典型应用场景与主流方案差异，最后组织成符合课程提交要求的调研正文。",
			"## Execution Steps",
			"1. " + strings.Join(plan, "\n1. "),
			"## Outputs",
			"报告正文应包含题目背景、相关定义与分类、关键机制解析、典型场景说明、方案对比分析、总结结论以及参考资料列表。",
			"## Review",
			"检查报告是否覆盖题目要求的关键知识点，是否给出清晰的对比分析，参考资料是否规范，结论是否与前文分析一致。",
		}, "\n")
	case "implementation":
		return strings.Join([]string{
			"# 课程项目实现报告",
			"## Assignment Overview",
			"课程类型：" + courseType,
			"作业主题：" + requirement,
			"## Overall Approach",
			"本报告围绕作业目标组织需求分析、架构设计、模块实现、测试验证与结果总结，重点说明如何完成代码与文档两类交付物。",
			"## Execution Steps",
			"1. " + strings.Join(plan, "\n1. "),
			"## Outputs",
			"报告正文应包含需求说明、系统设计、关键实现、测试结果、运行截图或示例、问题分析与项目总结。",
			"## Review",
			"检查实现说明是否能支撑代码结果，测试是否覆盖主要功能，运行结果是否与作业要求对应，交付物目录是否完整。",
		}, "\n")
	default:
		return strings.Join([]string{
			"# 实验报告",
			"## Assignment Overview",
			"课程类型：" + courseType,
			"作业主题：" + requirement,
			"## Overall Approach",
			"本报告围绕实验目标组织环境准备、步骤执行、结果记录与结论分析，确保整体结构符合课程实验报告的书写习惯。",
			"## Execution Steps",
			"1. " + strings.Join(plan, "\n1. "),
			"## Outputs",
			"报告正文应包含实验目的、实验环境、实验步骤、结果截图或数据、结果分析以及实验结论。",
			"## Review",
			"检查实验步骤是否可复现，结果与结论是否对应，截图、日志和关键数据是否齐全。",
		}, "\n")
	}
}

func inferAssignmentArchetype(requirement string) string {
	normalized := strings.ToLower(strings.TrimSpace(requirement))
	switch {
	case containsAny(normalized, "调研", "综述", "研究", "文献", "survey", "research"):
		return "research"
	case containsAny(normalized, "实现", "编码", "系统", "开发", "project", "implement", "code"):
		return "implementation"
	default:
		return "experiment"
	}
}

func containsAny(value string, candidates ...string) bool {
	for _, candidate := range candidates {
		if strings.Contains(value, candidate) {
			return true
		}
	}
	return false
}

func stringifyList(value any) []string {
	switch typed := value.(type) {
	case []string:
		return append([]string(nil), typed...)
	case []any:
		out := make([]string, 0, len(typed))
		for _, item := range typed {
			if text, ok := item.(string); ok && strings.TrimSpace(text) != "" {
				out = append(out, strings.TrimSpace(text))
			}
		}
		return out
	default:
		return nil
	}
}

func parseJSONStringArray(raw string) ([]string, error) {
	cleaned := stripMarkdownFence(raw)

	var values []string
	if err := json.Unmarshal([]byte(cleaned), &values); err != nil {
		return nil, err
	}

	out := make([]string, 0, len(values))
	for _, value := range values {
		value = strings.TrimSpace(value)
		if value != "" {
			out = append(out, value)
		}
	}
	if len(out) == 0 {
		return nil, fmt.Errorf("empty plan from llm")
	}
	return out, nil
}

func stripMarkdownFence(raw string) string {
	cleaned := strings.TrimSpace(raw)
	if strings.HasPrefix(cleaned, "```") {
		if idx := strings.Index(cleaned, "\n"); idx >= 0 {
			cleaned = cleaned[idx+1:]
		}
	}
	cleaned = strings.TrimSuffix(strings.TrimSpace(cleaned), "```")
	return strings.TrimSpace(cleaned)
}

func reportWorkflowID(ctx Context) string {
	if workflowID, ok := ctx["workflowID"].(string); ok && strings.TrimSpace(workflowID) != "" {
		return workflowID
	}
	return "workflow"
}

func workspacePathFromContext(ctx Context) string {
	path, _ := ctx["workspacePath"].(string)
	return strings.TrimSpace(path)
}

func writeAssignmentSnapshot(ctx Context, updates map[string]any) (string, error) {
	payload := map[string]any{}
	for key, value := range updates {
		payload[key] = value
	}
	return writeArtifactJSONWithContext(ctx, "assignment.json", payload)
}

func writePlanSnapshot(ctx Context, goal string, plan []string) (string, error) {
	payload := map[string]any{
		"goal": goal,
		"plan": plan,
	}
	return writeArtifactJSONWithContext(ctx, "plan.json", payload)
}

func writeReviewSnapshot(ctx Context, status string, notes []string) (string, error) {
	payload := map[string]any{
		"status": status,
		"notes":  notes,
	}
	return writeArtifactJSONWithContext(ctx, "review.json", payload)
}

func writeArchiveSnapshot(ctx Context, record string, memoryProfile map[string]any) (string, error) {
	payload := map[string]any{
		"record":        record,
		"memoryProfile": memoryProfile,
	}
	return writeArtifactJSONWithContext(ctx, "archive.json", payload)
}

func writeArtifactJSONWithContext(ctx Context, fileName string, payload any) (string, error) {
	workspacePath := workspacePathFromContext(ctx)
	workflowID := reportWorkflowID(ctx)
	data, err := json.MarshalIndent(payload, "", "  ")
	if err != nil {
		return "", err
	}
	return reporting.WriteArtifact(workspacePath, workflowID, fileName, string(data)+"\n")
}
