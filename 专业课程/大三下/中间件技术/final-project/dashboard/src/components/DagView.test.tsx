import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { buildFlowGraph, DagView } from "./DagView";
import type { WorkflowInstance, WorkflowNode } from "../hooks/useDashboardData";

const nodes: WorkflowNode[] = [
  { id: "ingest", type: "task", action: "react_ingest", state: "completed" },
  { id: "plan", type: "task", action: "react_plan", state: "running" },
  { id: "approve", type: "approval", state: "waiting_approval", message: "等待审批" },
];

const workflow: WorkflowInstance = {
  id: "wf-ui-1",
  name: "ui-demo",
  state: "waiting_approval",
  nodes,
  context: {},
  createdAt: Date.now(),
};

describe("DagView", () => {
  it("builds graph nodes and edges", () => {
    const graph = buildFlowGraph(nodes, "horizontal", "plan");

    expect(graph.nodes).toHaveLength(3);
    expect(graph.edges).toHaveLength(2);
    expect(graph.edges[1].label).toBe("等待确认");
  });

  it("renders workflow panels and supports layout toggle", async () => {
    const user = userEvent.setup();
    render(<DagView loading={false} workflow={workflow} />);

    expect(screen.getByText("ui-demo")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "横向泳道" })).toBeInTheDocument();
    expect(screen.getByText("获取作业要求")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "纵向时间线" }));
    expect(screen.getByRole("button", { name: "重新聚焦" })).toBeInTheDocument();
    expect(screen.getByText("ui-demo")).toBeInTheDocument();
  });
});
