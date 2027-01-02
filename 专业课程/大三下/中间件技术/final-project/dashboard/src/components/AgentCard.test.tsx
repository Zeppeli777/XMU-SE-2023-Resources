import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ServicePanel } from "./AgentCard";
import type { ReportPayload, ServiceStatus, WorkflowInstance } from "../hooks/useDashboardData";

const services: ServiceStatus[] = [
  {
    name: "kv-store",
    online: false,
  },
];

function createWorkflow(overrides?: Partial<WorkflowInstance>): WorkflowInstance {
  return {
    id: "wf-1",
    name: "demo",
    state: "running",
    createdAt: Date.now(),
    nodes: [
      { id: "ingest", type: "task", state: "completed" },
      { id: "plan", type: "task", state: "completed" },
      { id: "report", type: "task", state: "running" },
    ],
    context: {
      assignmentRequirement: "完成实验并生成报告",
      assignmentSourceType: "本地文件",
      assignmentSourceLocation: "C:\\demo\\assignment.md",
      workspacePath: "C:\\demo",
    },
    ...overrides,
  };
}

describe("ServicePanel", () => {
  it("refetches report when the same workflow produces report artifacts", async () => {
    const getReport = vi
      .fn<() => Promise<ReportPayload>>()
      .mockResolvedValueOnce({ content: "" })
      .mockResolvedValueOnce({
        content: "# 实验报告\n\n## Assignment Overview\n已生成正文",
        markdownPath: "C:\\demo\\.workflow-runtime\\reports\\wf-1\\report.md",
        docxPath: "C:\\demo\\.workflow-runtime\\reports\\wf-1\\report.docx",
      });

    const { rerender } = render(
      <ServicePanel services={services} workflow={createWorkflow()} getReport={getReport} />
    );

    await waitFor(() => expect(getReport).toHaveBeenCalledTimes(1));

    rerender(
      <ServicePanel
        services={services}
        workflow={createWorkflow({
          state: "waiting_approval",
          nodes: [
            { id: "ingest", type: "task", state: "completed" },
            { id: "plan", type: "task", state: "completed" },
            { id: "report", type: "task", state: "completed" },
            { id: "review", type: "task", state: "completed" },
          ],
          context: {
            assignmentRequirement: "完成实验并生成报告",
            assignmentSourceType: "本地文件",
            assignmentSourceLocation: "C:\\demo\\assignment.md",
            workspacePath: "C:\\demo",
            reportDocxPath: "C:\\demo\\.workflow-runtime\\reports\\wf-1\\report.docx",
          },
        })}
        getReport={getReport}
      />
    );

    await waitFor(() => expect(getReport).toHaveBeenCalledTimes(2));
    await waitFor(() => {
      expect(screen.getByText(/已生成正文/)).toBeInTheDocument();
      expect(screen.getByText(/report\.docx/)).toBeInTheDocument();
    });
  });
});
