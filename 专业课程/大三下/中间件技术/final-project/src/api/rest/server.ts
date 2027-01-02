// ============================================================================
// REST API Server — HTTP API 服务
// ============================================================================
// 提供工作流管理、Agent 查询、审批操作的 REST 接口
// ============================================================================

import express, { Request, Response, NextFunction } from "express";
import cors from "cors";
import { createServer, Server as HttpServer } from "http";
import { Scheduler } from "../../core/orchestrator/scheduler.js";
import { ServiceRegistry } from "../../core/registry/registry.js";
import { ApprovalGateway } from "../../core/approval/gateway.js";
import { TemplateRepository } from "../../knowledge/template-repo.js";
import { FingerprintManager } from "../../knowledge/fingerprint.js";
import {
  WorkflowDefinitionSchema,
  ApprovalAction,
  WorkflowDefinition,
} from "../../core/types.js";
import { DashboardWebSocket } from "../ws/dashboard.js";

/**
 * API 服务器
 *
 * 挂载所有 REST 路由和 WebSocket
 */
export function createApiServer(
  scheduler: Scheduler,
  registry: ServiceRegistry,
  approvalGateway: ApprovalGateway,
  templateRepo: TemplateRepository,
  fingerprintManager: FingerprintManager
): HttpServer {
  const app = express();
  const httpServer = createServer(app);

  // 初始化 WebSocket
  const wsHandler = new DashboardWebSocket(
    httpServer,
    scheduler,
    registry,
    approvalGateway
  );

  // ------------------------------------------------------------------
  // Middleware
  // ------------------------------------------------------------------
  app.use(cors());
  app.use(express.json());

  // 请求日志
  app.use((req: Request, _res: Response, next: NextFunction) => {
    console.log(`[API] ${req.method} ${req.path}`);
    next();
  });

  // ------------------------------------------------------------------
  // Workflow Routes
  // ------------------------------------------------------------------

  /** 提交工作流定义并开始执行 */
  app.post(
    "/api/workflows",
    async (req: Request, res: Response) => {
      try {
        const parsed = WorkflowDefinitionSchema.safeParse(req.body);
        if (!parsed.success) {
          res.status(400).json({
            error: "工作流定义格式错误",
            details: parsed.error.issues,
          });
          return;
        }

        const workflow: WorkflowDefinition = parsed.data;
        const instance = await scheduler.submit(workflow);

        res.status(201).json({
          instanceId: instance.instanceId,
          state: instance.state,
          message: "工作流已提交，开始执行",
        });
      } catch (error) {
        const msg =
          error instanceof Error ? error.message : String(error);
        res.status(500).json({ error: msg });
      }
    }
  );

  /** 获取所有工作流实例 */
  app.get("/api/workflows", (_req: Request, res: Response) => {
    const instances = scheduler.getAllInstances();
    res.json(
      instances.map((i) => ({
        instanceId: i.instanceId,
        workflowId: i.workflowId,
        workflowName: i.workflowName,
        state: i.state,
        nodes: Object.fromEntries(i.nodes),
        createdAt: i.createdAt,
        startedAt: i.startedAt,
        completedAt: i.completedAt,
      }))
    );
  });

  /** 获取单个工作流实例 */
  app.get(
    "/api/workflows/:instanceId",
    (req: Request, res: Response) => {
      try {
        const instance = scheduler.getInstance(req.params.instanceId as string);
        res.json({
          instanceId: instance.instanceId,
          workflowId: instance.workflowId,
          workflowName: instance.workflowName,
          state: instance.state,
          nodes: Object.fromEntries(instance.nodes),
          context: instance.context,
          createdAt: instance.createdAt,
          startedAt: instance.startedAt,
          completedAt: instance.completedAt,
          pendingApprovals: instance.pendingApprovals,
        });
      } catch {
        res.status(404).json({ error: "工作流实例不存在" });
      }
    }
  );

  /** 取消工作流 */
  app.post(
    "/api/workflows/:instanceId/cancel",
    async (req: Request, res: Response) => {
      try {
        await scheduler.cancel(req.params.instanceId as string);
        res.json({ message: "工作流已取消" });
      } catch (error) {
        const msg =
          error instanceof Error ? error.message : String(error);
        res.status(500).json({ error: msg });
      }
    }
  );

  // ------------------------------------------------------------------
  // Agent Routes
  // ------------------------------------------------------------------

  /** 获取所有已注册 Agent */
  app.get("/api/agents", (_req: Request, res: Response) => {
    const agents = registry.getAll();
    res.json(agents);
  });

  /** 获取在线 Agent */
  app.get("/api/agents/online", (_req: Request, res: Response) => {
    const agents = registry.getOnline();
    res.json(agents);
  });

  /** 获取所有能力列表 */
  app.get("/api/capabilities", (_req: Request, res: Response) => {
    const caps = registry.getCapabilities();
    res.json(caps);
  });

  // ------------------------------------------------------------------
  // Approval Routes
  // ------------------------------------------------------------------

  /** 获取待处理审批 */
  app.get("/api/approvals/pending", (_req: Request, res: Response) => {
    const approvals = approvalGateway.getPendingApprovals();
    res.json(approvals);
  });

  /** 审批操作 */
  app.post(
    "/api/approvals/:approvalId/resolve",
    async (req: Request, res: Response) => {
      try {
        const { action, comment } = req.body;
        if (!Object.values(ApprovalAction).includes(action)) {
          res.status(400).json({ error: `无效的审批操作: ${action}` });
          return;
        }

        const approvalId = req.params.approvalId as string;
        const result = await approvalGateway.resolveApproval(
          approvalId,
          action,
          comment
        );

        // 审批结果通知 Scheduler
        const [instanceId, nodeId] = approvalId.split(":");
        const approved = action === ApprovalAction.APPROVE;
        await scheduler.onApprovalResolved(instanceId, nodeId, approved);

        res.json(result);
      } catch (error) {
        const msg =
          error instanceof Error ? error.message : String(error);
        res.status(500).json({ error: msg });
      }
    }
  );

  // ------------------------------------------------------------------
  // Template Routes
  // ------------------------------------------------------------------

  /** 获取所有模板 */
  app.get("/api/templates", (req: Request, res: Response) => {
    const type = req.query.type as string | undefined;
    if (type && !["report", "code", "readme"].includes(type)) {
      res.status(400).json({ error: "无效的模板类型" });
      return;
    }
    const templates = type
      ? templateRepo.findByType(type as "report" | "code" | "readme")
      : templateRepo.getAll();
    res.json(templates);
  });

  /** 模板统计 */
  app.get("/api/templates/stats", (_req: Request, res: Response) => {
    res.json(templateRepo.stats());
  });

  // ------------------------------------------------------------------
  // Style / Fingerprint Routes
  // ------------------------------------------------------------------

  /** 获取用户风格指纹 */
  app.get(
    "/api/styles/:userId",
    (req: Request, res: Response) => {
      const fp = fingerprintManager.get(req.params.userId as string);
      res.json(fp);
    }
  );

  /** 获取风格注入提示词 */
  app.get(
    "/api/styles/:userId/prompts",
    (req: Request, res: Response) => {
      const userId = req.params.userId as string;
      const codePrompt = fingerprintManager.buildCodeStylePrompt(userId);
      const reportPrompt = fingerprintManager.buildReportStylePrompt(userId);
      res.json({ code: codePrompt, report: reportPrompt });
    }
  );

  // ------------------------------------------------------------------
  // Health Check
  // ------------------------------------------------------------------

  /** 健康检查 */
  app.get("/api/health", (_req: Request, res: Response) => {
    res.json({
      status: "ok",
      uptime: process.uptime(),
      timestamp: Date.now(),
    });
  });

  // ------------------------------------------------------------------
  // Error Handler
  // ------------------------------------------------------------------

  app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
    console.error("[API] 未处理错误:", err);
    res.status(500).json({ error: "内部服务器错误" });
  });

  return httpServer;
}

export { DashboardWebSocket };
