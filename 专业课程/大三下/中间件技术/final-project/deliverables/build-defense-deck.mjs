import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const outputDir = path.join(repoRoot, "outputs");
const previewDir = path.join(outputDir, "middleware-final-defense-preview");

function artifactToolEntrypoint() {
  const runtimeRoot = path.join(
    os.homedir(),
    ".cache",
    "codex-runtimes",
    "codex-primary-runtime",
    "dependencies",
    "node",
    "node_modules",
    "@oai",
    "artifact-tool"
  );

  const candidates = [
    path.join(runtimeRoot, "dist", "node", "artifact_tool.mjs"),
    path.join(runtimeRoot, "dist", "artifact_tool.mjs"),
  ];

  return candidates;
}

async function importArtifactTool() {
  for (const candidate of artifactToolEntrypoint()) {
    try {
      await fs.access(candidate);
      return import(pathToFileURL(candidate).href);
    } catch {
      continue;
    }
  }
  throw new Error("Could not locate bundled @oai/artifact-tool runtime.");
}

async function writeBlob(targetPath, blob) {
  await fs.mkdir(path.dirname(targetPath), { recursive: true });
  await fs.writeFile(targetPath, Buffer.from(await blob.arrayBuffer()));
}

function addText(slide, text, left, top, width, height, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    typeface: style.typeface ?? "Aptos",
    fontSize: style.fontSize ?? 22,
    color: style.color ?? "#0f172a",
    bold: style.bold ?? false,
    alignment: style.alignment ?? "left",
    verticalAlignment: style.verticalAlignment ?? "top",
  };
  return shape;
}

function addPanel(slide, left, top, width, height, options = {}) {
  return slide.shapes.add({
    geometry: options.geometry ?? "roundRect",
    position: { left, top, width, height },
    fill: options.fill ?? "#f8fafc",
    line: {
      style: "solid",
      fill: options.lineFill ?? "#cbd5e1",
      width: options.lineWidth ?? 1,
    },
    borderRadius: options.borderRadius ?? "rounded-2xl",
    shadow: options.shadow ?? "shadow-sm",
  });
}

function addRule(slide, left, top, width, color = "#38bdf8") {
  slide.shapes.add({
    geometry: "rect",
    position: { left, top, width, height: 5 },
    fill: color,
    line: { style: "solid", fill: color, width: 0 },
  });
}

function addBulletLines(slide, items, left, top, width, lineHeight = 34, style = {}) {
  items.forEach((item, index) => {
    addText(slide, `• ${item}`, left, top + index * lineHeight, width, lineHeight, style);
  });
}

function addFooter(slide, pageNumber) {
  addText(slide, `中间件课程大作业答辩  |  ${pageNumber}`, 930, 676, 280, 22, {
    fontSize: 14,
    color: "#64748b",
    alignment: "right",
  });
}

function slideCover(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#f8fbff";

  addPanel(slide, 58, 54, 1164, 612, {
    fill: "#ffffff",
    lineFill: "#dbeafe",
    lineWidth: 1.5,
    shadow: "shadow-md",
  });
  addRule(slide, 92, 100, 180, "#0ea5e9");
  addText(slide, "中间件课程大作业", 92, 132, 420, 50, {
    fontSize: 22,
    color: "#0369a1",
    bold: true,
  });
  addText(slide, "多 Agent 作业编排与人工审批中间件", 92, 200, 700, 120, {
    fontSize: 44,
    color: "#0f172a",
    bold: true,
  });
  addText(
    slide,
    "把作业获取、任务规划、工具执行、报告生成、人工确认和结果归档做成统一中间层平台",
    92,
    332,
    720,
    96,
    {
      fontSize: 24,
      color: "#334155",
    }
  );

  addPanel(slide, 850, 170, 300, 320, {
    fill: "#e0f2fe",
    lineFill: "#7dd3fc",
    shadow: "shadow-sm",
  });
  addText(slide, "核心关键词", 882, 204, 220, 40, {
    fontSize: 24,
    color: "#075985",
    bold: true,
  });
  addBulletLines(
    slide,
    ["Workflow Engine", "ReAct Runner", "Approval Gateway", "Tool Registry", "Dashboard + ReactFlow"],
    882,
    264,
    220,
    42,
    { fontSize: 22, color: "#0f172a" }
  );

  addText(slide, "技术栈：Go + TypeScript + React + ReactFlow", 92, 548, 500, 36, {
    fontSize: 20,
    color: "#475569",
  });
  addText(slide, "演示重点：中间件定位、编排能力、审批暂停、可观测性、可扩展性", 92, 588, 740, 36, {
    fontSize: 20,
    color: "#475569",
  });
  addFooter(slide, 1);
}

function slidePositioning(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "1. 为什么它是中间件，而不是普通应用", 72, 58, 760, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 200, "#0ea5e9");

  addPanel(slide, 72, 156, 520, 450, {
    fill: "#f8fafc",
    lineFill: "#cbd5e1",
  });
  addText(slide, "中间件视角", 104, 188, 220, 36, {
    fontSize: 26,
    bold: true,
    color: "#0f172a",
  });
  addBulletLines(
    slide,
    [
      "位于用户任务入口与底层工具/模型之间",
      "向上提供统一 API、审批和状态查询",
      "向下屏蔽工具、文件、服务接入细节",
      "强调编排、解耦、状态协调与能力复用",
      "同一平台可替换接入 LLM、KV、课程网站等下层实现",
    ],
    104,
    246,
    430,
    56,
    { fontSize: 21, color: "#334155" }
  );

  addPanel(slide, 648, 156, 560, 450, {
    fill: "#fff7ed",
    lineFill: "#fdba74",
  });
  addText(slide, "如果只是“应用了中间件”会是什么样", 680, 188, 420, 36, {
    fontSize: 26,
    bold: true,
    color: "#9a3412",
  });
  addBulletLines(
    slide,
    [
      "只做某个课程页面或自动化脚本",
      "工作流、审批、存储都写死在业务流程里",
      "更换底层服务时需要大量重写业务逻辑",
      "平台本身不提供通用编排与接入能力",
      "重点是“完成一次任务”，而不是“提供一层可复用能力”",
    ],
    680,
    246,
    456,
    56,
    { fontSize: 21, color: "#7c2d12" }
  );
  addFooter(slide, 2);
}

function slideArchitecture(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "2. 总体架构与模块分层", 72, 58, 560, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 170, "#14b8a6");

  const layers = [
    {
      title: "Dashboard Layer",
      subtitle: "React + Vite + ReactFlow",
      bullets: ["流程 DAG", "审批面板", "服务状态", "时间线与工件"],
      left: 86,
      top: 170,
      fill: "#ecfeff",
      line: "#67e8f9",
    },
    {
      title: "Workflow Backend",
      subtitle: "Go HTTP API + State Machine",
      bullets: ["工作流提交", "状态推进", "审批暂停/恢复", "运行上下文"],
      left: 408,
      top: 170,
      fill: "#eff6ff",
      line: "#93c5fd",
    },
    {
      title: "Runtime Core",
      subtitle: "ReAct Runner + Tool Registry",
      bullets: ["thought-action-observation", "工具解耦", "报告导出", "归档与记忆"],
      left: 730,
      top: 170,
      fill: "#f5f3ff",
      line: "#c4b5fd",
    },
  ];

  layers.forEach((layer) => {
    addPanel(slide, layer.left, layer.top, 236, 248, {
      fill: layer.fill,
      lineFill: layer.line,
      lineWidth: 1.5,
      shadow: "shadow-sm",
    });
    addText(slide, layer.title, layer.left + 18, layer.top + 18, 200, 36, {
      fontSize: 24,
      bold: true,
      color: "#0f172a",
    });
    addText(slide, layer.subtitle, layer.left + 18, layer.top + 56, 200, 32, {
      fontSize: 16,
      color: "#475569",
    });
    addBulletLines(slide, layer.bullets, layer.left + 18, layer.top + 108, 190, 34, {
      fontSize: 18,
      color: "#1e293b",
    });
  });

  addText(slide, "Optional Middleware Services", 432, 492, 380, 34, {
    fontSize: 24,
    bold: true,
    color: "#0f172a",
    alignment: "center",
  });
  addPanel(slide, 292, 536, 700, 96, {
    fill: "#f8fafc",
    lineFill: "#cbd5e1",
    geometry: "roundRect",
  });
  addText(
    slide,
    "Lab4 TCP KV  |  Lab5 Registry Discovery  |  Local Workspace FS  |  Future LLM / Course Adapters",
    328,
    566,
    628,
    32,
    {
      fontSize: 21,
      color: "#334155",
      alignment: "center",
    }
  );

  addText(slide, "本项目的关键不是某个单点服务，而是把这些能力收编到统一编排平台。", 72, 652, 720, 24, {
    fontSize: 18,
    color: "#64748b",
  });
  addFooter(slide, 3);
}

function slideWorkflow(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "3. 工作流、ReAct 与审批暂停机制", 72, 58, 660, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 230, "#8b5cf6");

  const steps = [
    ["Ingest", "解析作业来源与要求"],
    ["Plan", "生成任务计划"],
    ["Report", "导出 Markdown + DOCX"],
    ["Review", "形成审核结论"],
    ["Approval", "等待人工确认"],
    ["Archive", "归档结果与记忆"],
  ];

  steps.forEach(([title, desc], index) => {
    const left = 70 + index * 194;
    addPanel(slide, left, 216, 160, 150, {
      fill: index === 4 ? "#f5f3ff" : "#f8fafc",
      lineFill: index === 4 ? "#a78bfa" : "#cbd5e1",
      lineWidth: 1.5,
    });
    addText(slide, title, left + 20, 242, 120, 30, {
      fontSize: 24,
      bold: true,
      color: "#0f172a",
      alignment: "center",
    });
    addText(slide, desc, left + 16, 290, 128, 52, {
      fontSize: 18,
      color: "#475569",
      alignment: "center",
    });
    if (index < steps.length - 1) {
      addText(slide, "→", left + 164, 260, 28, 28, {
        fontSize: 28,
        color: "#94a3b8",
        bold: true,
        alignment: "center",
      });
    }
  });

  addPanel(slide, 72, 432, 544, 198, {
    fill: "#eff6ff",
    lineFill: "#93c5fd",
  });
  addText(slide, "统一 ReAct 模式", 102, 460, 220, 34, {
    fontSize: 26,
    bold: true,
    color: "#1d4ed8",
  });
  addText(slide, "Thought  →  Action(tool)  →  Observation  →  Context Update", 102, 512, 420, 34, {
    fontSize: 22,
    color: "#0f172a",
    bold: true,
  });
  addBulletLines(
    slide,
    [
      "当前为规则型 ReAct，便于演示与测试",
      "未来可直接替换 Thought 生成部分为真实 LLM",
      "保留同一套 Tool Registry 与工作流协议",
    ],
    102,
    556,
    460,
    28,
    { fontSize: 17, color: "#334155" }
  );

  addPanel(slide, 652, 432, 556, 198, {
    fill: "#fdf4ff",
    lineFill: "#d8b4fe",
  });
  addText(slide, "审批节点是课程场景的关键", 682, 460, 260, 34, {
    fontSize: 26,
    bold: true,
    color: "#7e22ce",
  });
  addBulletLines(
    slide,
    [
      "自动流程到关键节点必须可暂停",
      "用户可以 approve / reject 注入决策",
      "引擎需要支持挂起、恢复、终止和错误回收",
      "这使系统具备人机协同中间件特征",
    ],
    682,
    512,
    458,
    30,
    { fontSize: 18, color: "#4c1d95" }
  );
  addFooter(slide, 4);
}

function slideDashboard(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "4. Dashboard 与 ReactFlow 交互完善", 72, 58, 680, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 220, "#f97316");

  addPanel(slide, 72, 164, 566, 484, {
    fill: "#0f172a",
    lineFill: "#1e293b",
    lineWidth: 1.5,
  });
  addText(slide, "看板侧重点", 102, 194, 180, 34, {
    fontSize: 26,
    bold: true,
    color: "#f8fafc",
  });
  addBulletLines(
    slide,
    [
      "可拖拽 DAG，支持横向管道 / 纵向时间线",
      "节点选中、高亮与详情面板联动",
      "MiniMap、fit view、进度条、状态色映射",
      "审批面板、服务面板、执行时间线并列展示",
      "自定义作业表单支持工作目录选择、文件上传和技能勾选",
    ],
    102,
    250,
    474,
    54,
    { fontSize: 21, color: "#e2e8f0" }
  );

  addPanel(slide, 680, 164, 528, 228, {
    fill: "#fff7ed",
    lineFill: "#fdba74",
  });
  addText(slide, "本轮重点补强", 710, 192, 220, 32, {
    fontSize: 26,
    bold: true,
    color: "#9a3412",
  });
  addBulletLines(
    slide,
    [
      "Dashboard 数据归一化",
      "ReactFlow 单测运行环境补齐",
      "布局切换与节点边生成测试",
      "详情、审批与时间线联动校验",
    ],
    710,
    242,
    438,
    40,
    { fontSize: 19, color: "#7c2d12" }
  );

  addPanel(slide, 680, 420, 528, 228, {
    fill: "#f8fafc",
    lineFill: "#cbd5e1",
  });
  addText(slide, "无浏览器验收策略", 710, 448, 220, 32, {
    fontSize: 26,
    bold: true,
    color: "#0f172a",
  });
  addBulletLines(
    slide,
    [
      "不使用会导致 Codex App 崩溃的内置浏览器",
      "改为前端单测 + build + 后端 API 烟测",
      "PPT 自身导出预览图，人工检查版式",
      "以接口和构建结果代替交互录屏验收",
    ],
    710,
    500,
    438,
    38,
    { fontSize: 19, color: "#334155" }
  );
  addFooter(slide, 5);
}

function slideVerification(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "5. 测试、构建与运行验证", 72, 58, 560, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 190, "#22c55e");

  const cards = [
    {
      left: 72,
      top: 176,
      title: "Frontend",
      value: "Vitest 6/6",
      lines: ["ReactFlow 交互测试通过", "Dashboard build 通过", "Vite proxy 指向 127.0.0.1:19300"],
      fill: "#ecfdf5",
      line: "#86efac",
    },
    {
      left: 408,
      top: 176,
      title: "Backend",
      value: "go test ./...",
      lines: ["工作流引擎测试通过", "报告导出测试通过", "自定义请求与审批恢复路径通过"],
      fill: "#eff6ff",
      line: "#93c5fd",
    },
    {
      left: 744,
      top: 176,
      title: "Smoke Test",
      value: "API End-to-End",
      lines: ["POST /api/workflows 成功创建 wf-1", "实例推进到 waiting_approval", "报告工件已落盘生成"],
      fill: "#fff7ed",
      line: "#fdba74",
    },
  ];

  cards.forEach((card) => {
    addPanel(slide, card.left, card.top, 264, 248, {
      fill: card.fill,
      lineFill: card.line,
      lineWidth: 1.5,
    });
    addText(slide, card.title, card.left + 18, card.top + 18, 200, 30, {
      fontSize: 24,
      bold: true,
      color: "#0f172a",
    });
    addText(slide, card.value, card.left + 18, card.top + 62, 200, 40, {
      fontSize: 26,
      bold: true,
      color: "#111827",
    });
    addBulletLines(slide, card.lines, card.left + 18, card.top + 126, 214, 34, {
      fontSize: 17,
      color: "#334155",
    });
  });

  addPanel(slide, 72, 472, 1136, 150, {
    fill: "#f8fafc",
    lineFill: "#cbd5e1",
  });
  addText(slide, "已确认的运行结果", 102, 500, 220, 32, {
    fontSize: 26,
    bold: true,
    color: "#0f172a",
  });
  addText(
    slide,
    "运行时生成了 assignment.json、plan.json、report.md、report.docx 等工件；审批项保持 pending，符合“人工确认后再归档”的设计预期。",
    102,
    546,
    1000,
    52,
    {
      fontSize: 22,
      color: "#334155",
    }
  );
  addFooter(slide, 6);
}

function slideExtension(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#ffffff";

  addText(slide, "6. 扩展方向与答辩总结", 72, 58, 560, 44, {
    fontSize: 34,
    color: "#0f172a",
    bold: true,
  });
  addRule(slide, 72, 112, 180, "#06b6d4");

  addPanel(slide, 72, 172, 548, 430, {
    fill: "#f8fafc",
    lineFill: "#cbd5e1",
  });
  addText(slide, "后续可扩展方向", 102, 202, 220, 32, {
    fontSize: 26,
    bold: true,
    color: "#0f172a",
  });
  addBulletLines(
    slide,
    [
      "将轮询升级为 WebSocket 或事件总线",
      "把工作流状态持久化到 KV / SQLite / 向量库",
      "接入真实 LLM Provider 和模型路由策略",
      "增加课程网站、QQ、PDF/DOCX 等 source adapter",
      "扩展 style-memory，从历史作业提炼模板和表达偏好",
    ],
    102,
    256,
    458,
    58,
    { fontSize: 21, color: "#334155" }
  );

  addPanel(slide, 664, 172, 544, 430, {
    fill: "#ecfeff",
    lineFill: "#67e8f9",
  });
  addText(slide, "答辩可强调的三句话", 694, 202, 260, 32, {
    fontSize: 26,
    bold: true,
    color: "#0f172a",
  });
  addBulletLines(
    slide,
    [
      "这不是只会做一次作业的脚本，而是一层可复用的作业编排平台。",
      "它统一了任务接入、状态推进、审批暂停和工件落盘，具有明确中间层边界。",
      "前序实验的 KV 和注册发现被提升为平台能力，而不是孤立演示点。",
    ],
    694,
    258,
    438,
    76,
    { fontSize: 22, color: "#155e75" }
  );

  addText(slide, "结论：本项目符合“设计并实现一个体现中间件技术原理的软件”的课程要求。", 72, 644, 920, 26, {
    fontSize: 20,
    color: "#475569",
  });
  addFooter(slide, 7);
}

async function main() {
  const { Presentation, PresentationFile } = await importArtifactTool();
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(previewDir, { recursive: true });

  const presentation = Presentation.create({
    slideSize: { width: 1280, height: 720 },
  });

  slideCover(presentation);
  slidePositioning(presentation);
  slideArchitecture(presentation);
  slideWorkflow(presentation);
  slideDashboard(presentation);
  slideVerification(presentation);
  slideExtension(presentation);

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const preview = await presentation.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(previewDir, `${stem}.png`), preview);

    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(previewDir, `${stem}.layout.json`), await layout.text(), "utf8");
  }

  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(previewDir, "deck-montage.webp"), montage);

  const pptx = await PresentationFile.exportPptx(presentation);
  const pptxPath = path.join(outputDir, "middleware-final-defense.pptx");
  await pptx.save(pptxPath);

  const inspect = await presentation.inspect({
    kind: "slide,textbox,shape",
    maxChars: 12000,
  });
  await fs.writeFile(path.join(previewDir, "deck-inspect.ndjson"), inspect.ndjson, "utf8");

  console.log(
    JSON.stringify(
      {
        pptxPath,
        previewDir,
        slideCount: presentation.slides.items.length,
        montagePath: path.join(previewDir, "deck-montage.webp"),
      },
      null,
      2
    )
  );
}

main().catch((error) => {
  console.error(error?.stack || error?.message || String(error));
  process.exit(1);
});
