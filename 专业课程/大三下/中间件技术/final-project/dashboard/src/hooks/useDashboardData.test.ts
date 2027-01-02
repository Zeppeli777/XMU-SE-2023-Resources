import { describe, expect, it } from "vitest";
import {
  getNodeProgress,
  getWorkflowSummary,
  normalizeWorkflow,
  normalizeWorkflowState,
  type WorkflowInstance,
} from "./useDashboardData";

describe("useDashboardData helpers", () => {
  it("normalizes workflow payloads from backend", () => {
    const workflow = normalizeWorkflow({
      id: "wf-1",
      name: "demo",
      state: "waiting_approval",
      createdAt: 1,
      context: { source: "source: file=C:\\demo\\assignment.md" },
      nodes: [
        { id: "ingest", type: "task", action: "react_ingest", state: "completed" },
        { id: "approve", type: "approval", state: "waiting_approval", message: "请审批" },
      ],
    });

    expect(workflow.state).toBe("waiting_approval");
    expect(workflow.nodes[1].type).toBe("approval");
    expect(workflow.nodes[1].message).toBe("请审批");
  });

  it("falls back to running for unknown workflow state", () => {
    expect(normalizeWorkflowState("mystery")).toBe("running");
  });

  it("computes workflow progress", () => {
    const workflow = {
      id: "wf-2",
      name: "progress",
      state: "running",
      context: {},
      createdAt: 2,
      nodes: [
        { id: "a", type: "task", state: "completed" },
        { id: "b", type: "task", state: "completed" },
        { id: "c", type: "task", state: "running" },
      ],
    } as WorkflowInstance;

    expect(getNodeProgress(workflow)).toEqual({ completed: 2, total: 3, percent: 67 });
  });

  it("derives a readable workflow summary", () => {
    const workflow = {
      id: "wf-3",
      name: "summary",
      state: "completed",
      createdAt: 3,
      context: {
        assignmentSourceType: "本地文件",
        assignmentSourceLocation: "C:\\tasks\\lab.md",
        workspacePath: "C:\\workspace",
        assignmentRequirement: "完成实验并生成报告",
      },
      nodes: [],
    } as WorkflowInstance;

    expect(getWorkflowSummary(workflow)).toMatchObject({
      sourceType: "本地文件",
      sourceLocation: "C:\\tasks\\lab.md",
      workspacePath: "C:\\workspace",
      requirement: "完成实验并生成报告",
    });
  });
});
