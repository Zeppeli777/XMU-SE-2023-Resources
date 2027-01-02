import {
  Background,
  Controls,
  MarkerType,
  MiniMap,
  type Edge,
  type Node,
  type NodeMouseHandler,
  Panel,
  Position,
  ReactFlow,
  ReactFlowProvider,
  useEdgesState,
  useNodesState,
  useReactFlow,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useEffect, useMemo, useState } from "react";
import {
  FALLBACK_WORKFLOW_NODES,
  NODE_LABELS,
  NODE_STATE_META,
  getNodeProgress,
  type WorkflowInstance,
  type WorkflowNode,
} from "../hooks/useDashboardData";

interface Props {
  loading: boolean;
  workflow?: WorkflowInstance;
}

type LayoutDirection = "horizontal" | "vertical";

const DEFAULT_NODE_WIDTH = 232;
const DEFAULT_NODE_HEIGHT = 124;

export function buildFlowGraph(
  workflowNodes: WorkflowNode[],
  direction: LayoutDirection,
  selectedNodeId?: string
): { nodes: Node[]; edges: Edge[] } {
  const isHorizontal = direction === "horizontal";
  const nodes: Node[] = workflowNodes.map((node, index) => {
    const meta = NODE_STATE_META[node.state];
    const selected = selectedNodeId === node.id;
    const row = isHorizontal ? index % 2 : 0;
    const column = isHorizontal ? Math.floor(index / 2) : index;

    return {
      id: node.id,
      position: {
        x: isHorizontal ? 80 + column * 320 : 120 + row * 20,
        y: isHorizontal ? 120 + row * 180 : 80 + column * 160,
      },
      sourcePosition: isHorizontal ? Position.Right : Position.Bottom,
      targetPosition: isHorizontal ? Position.Left : Position.Top,
      data: {
        node,
        title: NODE_LABELS[node.id] ?? node.id,
      },
      draggable: true,
      selectable: true,
      style: {
        width: DEFAULT_NODE_WIDTH,
        minHeight: DEFAULT_NODE_HEIGHT,
        borderRadius: 18,
        border: `1.5px solid ${meta.color}`,
        background:
          selected
            ? `linear-gradient(135deg, rgba(15,23,42,0.96), ${hexToAlpha(meta.color, 0.28)})`
            : `linear-gradient(135deg, rgba(15,23,42,0.92), ${hexToAlpha(meta.color, 0.18)})`,
        color: "#e2e8f0",
        boxShadow: selected
          ? `0 0 0 1px ${hexToAlpha(meta.color, 0.45)}, 0 24px 48px ${hexToAlpha(meta.color, 0.22)}`
          : `0 18px 30px rgba(2,6,23,0.30)`,
        padding: 0,
      },
    };
  });

  const edges: Edge[] = workflowNodes.slice(0, -1).map((node, index) => {
    const target = workflowNodes[index + 1];
    const targetMeta = NODE_STATE_META[target.state];
    return {
      id: `${node.id}-${target.id}`,
      source: node.id,
      target: target.id,
      animated: target.state === "running",
      markerEnd: {
        type: MarkerType.ArrowClosed,
        width: 18,
        height: 18,
        color: targetMeta.color,
      },
      style: {
        stroke: targetMeta.color,
        strokeWidth: target.state === "running" ? 3 : 2,
      },
      label:
        target.state === "waiting_approval"
          ? "等待确认"
          : target.state === "failed"
            ? "异常中断"
            : "",
      labelStyle: {
        fill: "#cbd5e1",
        fontSize: 12,
      },
    };
  });

  return { nodes, edges };
}

function hexToAlpha(hex: string, alpha: number) {
  const safe = hex.replace("#", "");
  const bigint = Number.parseInt(safe, 16);
  const r = (bigint >> 16) & 255;
  const g = (bigint >> 8) & 255;
  const b = bigint & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

function FlowInner({ loading, workflow }: Props) {
  const workflowNodes = workflow?.nodes?.length ? workflow.nodes : FALLBACK_WORKFLOW_NODES;
  const [selectedNodeId, setSelectedNodeId] = useState<string | undefined>(workflowNodes[0]?.id);
  const [direction, setDirection] = useState<LayoutDirection>("horizontal");
  const [showMinimap, setShowMinimap] = useState(true);
  const progress = useMemo(() => getNodeProgress(workflow), [workflow]);
  const graph = useMemo(
    () => buildFlowGraph(workflowNodes, direction, selectedNodeId),
    [workflowNodes, direction, selectedNodeId]
  );

  const [nodes, setNodes, onNodesChange] = useNodesState(graph.nodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(graph.edges);
  const { fitView } = useReactFlow();

  useEffect(() => {
    setNodes(graph.nodes);
    setEdges(graph.edges);
  }, [graph, setEdges, setNodes]);

  useEffect(() => {
    if (!selectedNodeId && workflowNodes[0]) {
      setSelectedNodeId(workflowNodes[0].id);
    }
  }, [selectedNodeId, workflowNodes]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void fitView({ duration: 300, padding: 0.2 });
    }, 60);
    return () => window.clearTimeout(timer);
  }, [fitView, workflow?.id, direction, workflowNodes.length]);

  const selectedNode = workflowNodes.find((node) => node.id === selectedNodeId) ?? workflowNodes[0];
  const selectedMeta = NODE_STATE_META[selectedNode?.state ?? "pending"];

  const onNodeClick: NodeMouseHandler = (_event, node) => {
    setSelectedNodeId(node.id);
  };

  return (
    <div className="relative h-full w-full bg-[radial-gradient(circle_at_top_left,_rgba(14,165,233,0.08),_transparent_28%),radial-gradient(circle_at_bottom_right,_rgba(168,85,247,0.10),_transparent_30%),linear-gradient(180deg,_#020617_0%,_#0f172a_55%,_#111827_100%)]">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.45}
        maxZoom={1.6}
        proOptions={{ hideAttribution: true }}
      >
        <Background color="#243244" gap={22} size={1.2} />
        <Controls
          showInteractive={false}
          className="[&_button]:border-slate-700 [&_button]:bg-slate-900 [&_button]:text-slate-200"
        />
        {showMinimap && (
          <MiniMap
            pannable
            zoomable
            nodeStrokeWidth={3}
            className="!hidden !rounded-2xl !border !border-slate-700 !bg-slate-950/90 sm:!block"
            nodeColor={(node) => {
              const state = workflowNodes.find((item) => item.id === node.id)?.state ?? "pending";
              return NODE_STATE_META[state].color;
            }}
          />
        )}

        <Panel position="top-left">
          <div className="w-[calc(100vw-32px)] max-w-[340px] rounded-3xl border border-slate-700/70 bg-slate-950/90 p-4 shadow-2xl shadow-slate-950/40 backdrop-blur md:p-5">
            <div className="flex items-start justify-between gap-4">
              <div>
                <div className="text-[11px] uppercase tracking-[0.25em] text-cyan-300/80">
                  Harness Dashboard
                </div>
                <h2 className="mt-2 text-lg font-semibold text-slate-50">
                  {workflow?.name ?? "assignment-react-demo"}
                </h2>
                <p className="mt-2 text-sm leading-6 text-slate-400">
                  {loading
                    ? "正在从后端同步工作流状态。"
                    : workflow
                      ? `实例 ${workflow.id}，当前状态 ${workflow.state}。点击节点可查看详情，拖动节点可调整布局。`
                      : "尚未启动工作流。你可以先提交默认流程或自定义作业。"}
                </p>
              </div>
              <div
                className={`rounded-full border px-3 py-1 text-xs font-medium ${statusChipClass(
                  workflow?.state
                )}`}
              >
                {workflow?.state ?? "idle"}
              </div>
            </div>

            <div className="mt-5">
              <div className="mb-2 flex items-center justify-between text-xs text-slate-400">
                <span>执行进度</span>
                <span>
                  {progress.completed}/{progress.total || workflowNodes.length}
                </span>
              </div>
              <div className="h-2 rounded-full bg-slate-800">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-cyan-400 to-emerald-400 transition-all"
                  style={{ width: `${progress.percent || 0}%` }}
                />
              </div>
            </div>

            <div className="mt-5 flex flex-wrap gap-2">
              <ActionButton onClick={() => setDirection("horizontal")} active={direction === "horizontal"}>
                横向泳道
              </ActionButton>
              <ActionButton onClick={() => setDirection("vertical")} active={direction === "vertical"}>
                纵向时间线
              </ActionButton>
              <ActionButton onClick={() => void fitView({ duration: 250, padding: 0.2 })}>
                重新聚焦
              </ActionButton>
              <ActionButton onClick={() => setShowMinimap((current) => !current)}>
                {showMinimap ? "隐藏缩略图" : "显示缩略图"}
              </ActionButton>
            </div>
          </div>
        </Panel>

        <Panel position="top-right" className="hidden md:block">
          <div className="w-[320px] rounded-3xl border border-slate-700/70 bg-slate-950/85 p-5 shadow-2xl shadow-slate-950/40 backdrop-blur">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="text-sm font-semibold text-slate-50">
                  {selectedNode ? NODE_LABELS[selectedNode.id] ?? selectedNode.id : "节点详情"}
                </div>
                <div className="mt-1 font-mono text-xs text-slate-500">
                  {selectedNode?.action ?? selectedNode?.type ?? "无选中节点"}
                </div>
              </div>
              {selectedNode && (
                <span
                  className={`rounded-full border px-2.5 py-1 text-[11px] font-medium ${selectedMeta.bgClass} ${selectedMeta.borderClass} ${selectedMeta.textClass}`}
                >
                  {selectedNode.state}
                </span>
              )}
            </div>

            {selectedNode ? (
              <div className="mt-4 space-y-3 text-sm text-slate-300">
                <DetailRow label="节点类型" value={selectedNode.type} />
                <DetailRow
                  label="描述"
                  value={
                    selectedNode.message ??
                    (selectedNode.type === "approval"
                      ? "等待用户确认后继续归档。"
                      : "节点会在对应 Agent 中执行具体动作。")
                  }
                />
                {selectedNode.error && <DetailRow label="错误信息" value={selectedNode.error} tone="danger" />}
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-3 text-xs leading-6 text-slate-400">
                  交互提示：单击节点查看详情；拖动节点可自定义摆放；点击“重新聚焦”恢复自动视图。
                </div>
              </div>
            ) : (
              <div className="mt-4 text-sm text-slate-400">当前没有可显示的节点。</div>
            )}
          </div>
        </Panel>
      </ReactFlow>
    </div>
  );
}

export function DagView(props: Props) {
  return (
    <ReactFlowProvider>
      <FlowInner {...props} />
    </ReactFlowProvider>
  );
}

function ActionButton({
  active,
  children,
  onClick,
}: {
  active?: boolean;
  children: React.ReactNode;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`rounded-full border px-3 py-1.5 text-xs transition ${
        active
          ? "border-cyan-400/80 bg-cyan-500/15 text-cyan-100"
          : "border-slate-700 bg-slate-900/90 text-slate-300 hover:border-slate-500 hover:text-slate-100"
      }`}
    >
      {children}
    </button>
  );
}

function DetailRow({
  label,
  value,
  tone = "normal",
}: {
  label: string;
  value: string;
  tone?: "normal" | "danger";
}) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className={`mt-1 text-sm ${tone === "danger" ? "text-rose-200" : "text-slate-200"}`}>
        {value}
      </div>
    </div>
  );
}

function statusChipClass(state?: WorkflowInstance["state"]) {
  switch (state) {
    case "completed":
      return "border-emerald-400/70 bg-emerald-500/15 text-emerald-100";
    case "failed":
      return "border-rose-400/70 bg-rose-500/15 text-rose-100";
    case "waiting_approval":
      return "border-violet-400/70 bg-violet-500/15 text-violet-100";
    case "running":
      return "border-amber-400/70 bg-amber-500/15 text-amber-100";
    default:
      return "border-slate-600 bg-slate-800 text-slate-200";
  }
}
