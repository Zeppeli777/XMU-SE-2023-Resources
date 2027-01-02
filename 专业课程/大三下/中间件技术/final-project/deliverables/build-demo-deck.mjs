import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const outputDir = path.join(repoRoot, "outputs");
const previewDir = path.join(outputDir, "middleware-demo-preview");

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
  return [
    path.join(runtimeRoot, "dist", "node", "artifact_tool.mjs"),
    path.join(runtimeRoot, "dist", "artifact_tool.mjs"),
  ];
}

async function importArtifactTool() {
  for (const candidate of artifactToolEntrypoint()) {
    try {
      await fs.access(candidate);
      return import(pathToFileURL(candidate).href);
    } catch {}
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
    fontSize: style.fontSize ?? 24,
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

function bullets(slide, items, left, top, width, lineHeight = 34, style = {}) {
  items.forEach((item, index) => {
    addText(slide, `• ${item}`, left, top + index * lineHeight, width, lineHeight, style);
  });
}

function footer(slide, page, label = "项目演示说明") {
  addText(slide, `${label}  |  ${page}`, 970, 682, 230, 20, {
    fontSize: 13,
    color: "#64748b",
    alignment: "right",
  });
}

function slideOverview(p) {
  const slide = p.slides.add();
  slide.background.fill = "#f8fbff";
  addPanel(slide, 56, 52, 1168, 616, { fill: "#ffffff", lineFill: "#dbeafe", lineWidth: 1.5, shadow: "shadow-md" });
  addText(slide, "项目演示说明", 84, 86, 220, 28, { fontSize: 20, color: "#0369a1", bold: true });
  addText(slide, "多 Agent 作业编排与人工审批中间件", 84, 150, 760, 62, { fontSize: 40, bold: true });
  addText(slide, "一个面向课程作业自动完成场景的中间层平台，而不是单一业务页面。", 84, 236, 760, 44, {
    fontSize: 24,
    color: "#475569",
  });
  addPanel(slide, 856, 128, 296, 220, { fill: "#ecfeff", lineFill: "#67e8f9" });
  addText(slide, "演示主线", 888, 156, 180, 30, { fontSize: 24, bold: true, color: "#0f172a" });
  bullets(slide, ["提交作业", "工作流推进", "审批暂停", "工件导出"], 888, 206, 188, 38, { fontSize: 20 });
  addPanel(slide, 84, 340, 1068, 246, { fill: "#f8fafc", lineFill: "#cbd5e1" });
  addText(slide, "你在演示时可以这样开场：系统接收作业来源和技能画像后，进入统一工作流；不同 Agent 通过 ReAct 方式调用工具；在生成报告和审核结论后，流程会在人工审批节点停住，等待用户确认，再决定是否归档。", 114, 388, 1008, 138, {
    fontSize: 24,
    color: "#1f2937",
  });
  footer(slide, 1);
}

function slideRuntime(p) {
  const slide = p.slides.add();
  slide.background.fill = "#ffffff";
  addText(slide, "1. 演示时重点说明的运行时结构", 72, 58, 760, 42, { fontSize: 34, bold: true });
  addPanel(slide, 72, 146, 1136, 476, { fill: "#ffffff", lineFill: "#e2e8f0", lineWidth: 0 });
  const blocks = [
    ["用户输入", ["课程类型", "作业来源", "技能勾选"], 80, "#ecfeff", "#67e8f9"],
    ["Workflow API", ["统一提交入口", "状态查询", "审批处理"], 300, "#eff6ff", "#93c5fd"],
    ["Engine + ReAct", ["节点推进", "thought/action", "上下文更新"], 520, "#f5f3ff", "#c4b5fd"],
    ["Tool Layer", ["报告导出", "文件接入", "KV/Registry"], 740, "#fff7ed", "#fdba74"],
    ["Artifacts", ["report.docx", "plan.json", "review.json"], 960, "#ecfdf5", "#86efac"],
  ];
  blocks.forEach(([title, items, left, fill, line]) => {
    addPanel(slide, left, 230, 180, 210, { fill, lineFill: line, lineWidth: 1.5 });
    addText(slide, title, left + 18, 256, 144, 32, { fontSize: 24, bold: true, alignment: "center" });
    bullets(slide, items, left + 20, 316, 140, 34, { fontSize: 18, color: "#334155" });
  });
  ["→", "→", "→", "→"].forEach((arrow, index) => {
    addText(slide, arrow, 260 + index * 220, 312, 26, 26, { fontSize: 28, bold: true, color: "#94a3b8", alignment: "center" });
  });
  addText(slide, "这一页不是讲技术细节，而是让老师在 15 秒内看懂系统处于“任务入口”和“底层能力”之间。", 72, 656, 900, 22, { fontSize: 18, color: "#64748b" });
  footer(slide, 2);
}

function slideFlow(p) {
  const slide = p.slides.add();
  slide.background.fill = "#ffffff";
  addText(slide, "2. 现场演示建议顺序", 72, 58, 520, 42, { fontSize: 34, bold: true });
  const steps = [
    ["Step 1", "在 Dashboard 里选择工作目录、来源模式和技能画像"],
    ["Step 2", "提交工作流，观察 DAG 节点从 pending 进入 running"],
    ["Step 3", "说明 report/review 已生成工件，并展示输出路径"],
    ["Step 4", "停在 approval 节点，强调人机协同而非黑箱自动化"],
    ["Step 5", "approve 后进入 archive，说明记忆和归档设计"],
  ];
  steps.forEach(([tag, desc], idx) => {
    const top = 136 + idx * 102;
    addPanel(slide, 88, top, 140, 72, { fill: "#0f172a", lineFill: "#0f172a", lineWidth: 0 });
    addText(slide, tag, 88, top + 20, 140, 24, { fontSize: 22, color: "#f8fafc", bold: true, alignment: "center" });
    addPanel(slide, 252, top, 900, 72, { fill: idx % 2 === 0 ? "#f8fafc" : "#eff6ff", lineFill: "#dbeafe" });
    addText(slide, desc, 278, top + 18, 850, 34, { fontSize: 22, color: "#1f2937" });
  });
  addPanel(slide, 88, 662, 1064, 26, { fill: "#e2e8f0", lineFill: "#e2e8f0", lineWidth: 0, geometry: "rect", borderRadius: "rounded-none" });
  footer(slide, 3);
}

function slideDashboardTips(p) {
  const slide = p.slides.add();
  slide.background.fill = "#ffffff";
  addText(slide, "3. Dashboard 里值得点给老师看的交互", 72, 58, 700, 42, { fontSize: 34, bold: true });
  addPanel(slide, 72, 142, 540, 474, { fill: "#0f172a", lineFill: "#1e293b" });
  addText(slide, "可视化看板", 102, 172, 200, 30, { fontSize: 26, color: "#f8fafc", bold: true });
  bullets(slide, [
    "横向 / 纵向布局切换",
    "节点选中与详情联动",
    "MiniMap 与 fitView",
    "审批侧栏与时间线",
    "工作流进度条与工件路径"
  ], 102, 232, 420, 50, { fontSize: 21, color: "#e2e8f0" });
  addPanel(slide, 656, 142, 552, 222, { fill: "#fff7ed", lineFill: "#fdba74" });
  addText(slide, "一句解释", 686, 170, 140, 28, { fontSize: 24, bold: true, color: "#9a3412" });
  addText(slide, "这个界面不是单纯把节点画出来，而是在展示中间件运行态：当前在哪个节点、为什么暂停、下游会产出什么。", 686, 218, 476, 94, { fontSize: 21, color: "#7c2d12" });
  addPanel(slide, 656, 394, 552, 222, { fill: "#ecfeff", lineFill: "#67e8f9" });
  addText(slide, "你可以强调的实现点", 686, 422, 240, 28, { fontSize: 24, bold: true, color: "#155e75" });
  bullets(slide, ["ReactFlow 交互增强已补完", "Vitest 单测 6/6 通过", "无需 app 内浏览器也能靠测试和 API 验证"], 686, 470, 470, 42, { fontSize: 20, color: "#164e63" });
  footer(slide, 4);
}

function slideArtifacts(p) {
  const slide = p.slides.add();
  slide.background.fill = "#ffffff";
  addText(slide, "4. 演示结束时的落点", 72, 58, 520, 42, { fontSize: 34, bold: true });
  addPanel(slide, 72, 150, 1136, 196, { fill: "#f8fafc", lineFill: "#cbd5e1" });
  addText(slide, "展示可交付工件", 102, 180, 220, 30, { fontSize: 26, bold: true });
  bullets(slide, [
    "report.docx / report.pdf 说明系统不仅执行任务，还沉淀文档结果",
    "plan.json / review.json / archive.json 体现工作流上下文与归档轨迹",
    "审批项 pending/approved 的状态变化体现人机协同能力"
  ], 102, 232, 1000, 40, { fontSize: 22, color: "#334155" });
  addPanel(slide, 72, 388, 548, 228, { fill: "#eff6ff", lineFill: "#93c5fd" });
  addText(slide, "如果老师追问“为什么不是应用”", 102, 420, 360, 30, { fontSize: 26, bold: true, color: "#1d4ed8" });
  bullets(slide, [
    "因为它输出的是统一编排、审批和接入能力",
    "换下层工具或服务，不需要推翻上层接口",
    "它更像作业自动化场景的专用中间层平台"
  ], 102, 474, 460, 40, { fontSize: 20, color: "#1e3a8a" });
  addPanel(slide, 660, 388, 548, 228, { fill: "#f0fdf4", lineFill: "#86efac" });
  addText(slide, "如果老师追问“还能做什么”", 690, 420, 280, 30, { fontSize: 26, bold: true, color: "#166534" });
  bullets(slide, [
    "接入真实 LLM provider 做 Thought 生成",
    "把历史作业提炼成 style-memory",
    "接入 QQ/课程平台/PDF 解析等 adapter"
  ], 690, 474, 458, 40, { fontSize: 20, color: "#166534" });
  footer(slide, 5);
}

async function main() {
  const { Presentation, PresentationFile } = await importArtifactTool();
  await fs.mkdir(outputDir, { recursive: true });
  await fs.mkdir(previewDir, { recursive: true });

  const p = Presentation.create({ slideSize: { width: 1280, height: 720 } });
  slideOverview(p);
  slideRuntime(p);
  slideFlow(p);
  slideDashboardTips(p);
  slideArtifacts(p);

  for (const [index, slide] of p.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const preview = await p.export({ slide, format: "png", scale: 1 });
    await writeBlob(path.join(previewDir, `${stem}.png`), preview);
  }

  const montage = await p.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(previewDir, "deck-montage.webp"), montage);

  const pptxPath = path.join(outputDir, "middleware-demo-slides.pptx");
  const pptx = await PresentationFile.exportPptx(p);
  await pptx.save(pptxPath);

  console.log(JSON.stringify({ pptxPath, previewDir, slideCount: p.slides.items.length }, null, 2));
}

main().catch((error) => {
  console.error(error?.stack || error?.message || String(error));
  process.exit(1);
});
