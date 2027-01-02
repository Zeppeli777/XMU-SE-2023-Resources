// ============================================================================
// DAG Engine — DAG 解析 & 拓扑排序 & 依赖解析
// ============================================================================
// 体现中间件概念：工作流编排（类比 Airflow/Temporal 的 DAG 调度核心）
// ============================================================================

import { WorkflowDefinition, WorkflowNode } from "../types.js";
import {
  AdjacencyList,
  ReverseAdjacencyList,
  TopologicalLayers,
} from "./types.js";

/**
 * DAG 引擎
 *
 * 职责：
 * 1. 解析工作流定义 → 邻接表（正向 & 反向）
 * 2. 拓扑排序 → 分层执行计划
 * 3. 依赖检查 → 判断节点是否就绪
 * 4. 环检测 → 拒绝非法 DAG
 */
export class DagEngine {
  private adjacency: AdjacencyList = new Map();
  private reverseAdjacency: ReverseAdjacencyList = new Map();
  private nodeMap: Map<string, WorkflowNode> = new Map();

  /**
   * 加载工作流定义，构建 DAG 数据结构
   * @throws 如果 DAG 包含环
   */
  load(workflow: WorkflowDefinition): void {
    this.adjacency.clear();
    this.reverseAdjacency.clear();
    this.nodeMap.clear();

    // 注册所有节点
    for (const node of workflow.nodes) {
      if (this.nodeMap.has(node.id)) {
        throw new Error(`DAG节点ID重复: "${node.id}"`);
      }
      this.nodeMap.set(node.id, node);
      this.adjacency.set(node.id, []);
      this.reverseAdjacency.set(node.id, []);
    }

    // 构建邻接表
    for (const edge of workflow.edges) {
      if (!this.nodeMap.has(edge.from)) {
        throw new Error(`DAG边引用未知源节点: "${edge.from}"`);
      }
      if (!this.nodeMap.has(edge.to)) {
        throw new Error(`DAG边引用未知目标节点: "${edge.to}"`);
      }

      // 正向：from → to
      this.adjacency.get(edge.from)!.push(edge.to);
      // 反向：to ← from（用于依赖回溯）
      this.reverseAdjacency.get(edge.to)!.push(edge.from);
    }

    // 环检测
    const cycle = this.detectCycle();
    if (cycle) {
      throw new Error(
        `DAG包含环: ${cycle.join(" → ")}`
      );
    }
  }

  /**
   * 拓扑排序（Kahn 算法 + 分层）
   * 返回分层的执行计划，同层节点可并行执行
   */
  topologicalSort(): TopologicalLayers {
    const inDegree = new Map<string, number>();
    const nodeIds = Array.from(this.nodeMap.keys());

    // 计算入度
    for (const id of nodeIds) {
      inDegree.set(id, this.reverseAdjacency.get(id)!.length);
    }

    const layers: string[][] = [];
    const nodeLayer = new Map<string, number>();

    // Kahn BFS 分层
    let currentLayer = 0;
    // eslint-disable-next-line no-constant-condition
    while (true) {
      const ready: string[] = [];

      for (const id of nodeIds) {
        if (inDegree.get(id) === 0 && !nodeLayer.has(id)) {
          ready.push(id);
        }
      }

      if (ready.length === 0) break;

      layers.push(ready);
      for (const id of ready) {
        nodeLayer.set(id, currentLayer);
        // 减少后继节点的入度
        for (const successor of this.adjacency.get(id)!) {
          inDegree.set(successor, inDegree.get(successor)! - 1);
        }
      }
      currentLayer++;
    }

    // 检查是否有未排序节点（理论上不会，因为环检测已通过）
    const unsorted = nodeIds.filter((id) => !nodeLayer.has(id));
    if (unsorted.length > 0) {
      throw new Error(
        `拓扑排序失败，未排序节点: ${unsorted.join(", ")}`
      );
    }

    return { layers, nodeLayer };
  }

  /**
   * 检查节点的所有依赖是否已满足
   * @returns true 如果所有前置节点状态都是 COMPLETED 或 SKIPPED
   */
  areDependenciesMet(
    nodeId: string,
    completedNodes: Set<string>,
    skippedNodes: Set<string>
  ): boolean {
    const dependencies = this.reverseAdjacency.get(nodeId) || [];
    if (dependencies.length === 0) return true;

    const satisfied = new Set([...completedNodes, ...skippedNodes]);
    return dependencies.every((dep) => satisfied.has(dep));
  }

  /**
   * 获取节点的所有前置依赖
   */
  getDependencies(nodeId: string): string[] {
    return [...(this.reverseAdjacency.get(nodeId) || [])];
  }

  /**
   * 获取节点的所有后继
   */
  getSuccessors(nodeId: string): string[] {
    return [...(this.adjacency.get(nodeId) || [])];
  }

  /**
   * 获取入口节点（入度为 0 的节点）
   */
  getEntryNodes(): string[] {
    const entries: string[] = [];
    for (const [id, deps] of this.reverseAdjacency) {
      if (deps.length === 0) entries.push(id);
    }
    return entries;
  }

  /**
   * 获取出口节点（出度为 0 的节点）
   */
  getExitNodes(): string[] {
    const exits: string[] = [];
    for (const [id, successors] of this.adjacency) {
      if (successors.length === 0) exits.push(id);
    }
    return exits;
  }

  /** 获取节点定义 */
  getNode(id: string): WorkflowNode | undefined {
    return this.nodeMap.get(id);
  }

  /** 获取所有节点 ID */
  getAllNodeIds(): string[] {
    return Array.from(this.nodeMap.keys());
  }

  /** 节点总数 */
  get nodeCount(): number {
    return this.nodeMap.size;
  }

  // ------------------------------------------------------------------
  // Private Helpers
  // ------------------------------------------------------------------

  /**
   * DFS 环检测（三色标记法）
   * WHITE (未访问) → GRAY (访问中) → BLACK (已完成)
   * @returns 环路径，若无环则返回 null
   */
  private detectCycle(): string[] | null {
    enum Color {
      WHITE,
      GRAY,
      BLACK,
    }
    const color = new Map<string, Color>();
    const parent = new Map<string, string>();

    for (const id of this.nodeMap.keys()) {
      color.set(id, Color.WHITE);
    }

    for (const id of this.nodeMap.keys()) {
      if (color.get(id) === Color.WHITE) {
        const cycleNode = this.dfsVisit(id, color, parent);
        if (cycleNode) {
          return this.reconstructCycle(cycleNode, parent);
        }
      }
    }

    return null;
  }

  private dfsVisit(
    node: string,
    color: Map<string, number>,
    parent: Map<string, string>
  ): string | null {
    color.set(node, 1); // GRAY

    for (const successor of this.adjacency.get(node) || []) {
      if (color.get(successor) === 1) {
        // 发现环
        parent.set(successor, node);
        return successor;
      }
      if (color.get(successor) === 0) {
        // WHITE
        parent.set(successor, node);
        const cycleNode = this.dfsVisit(successor, color, parent);
        if (cycleNode) return cycleNode;
      }
    }

    color.set(node, 2); // BLACK
    return null;
  }

  private reconstructCycle(
    startNode: string,
    parent: Map<string, string>
  ): string[] {
    const cycle: string[] = [startNode];
    let current = parent.get(startNode)!;
    while (current !== startNode) {
      cycle.push(current);
      current = parent.get(current)!;
    }
    cycle.push(startNode);
    return cycle.reverse();
  }
}
