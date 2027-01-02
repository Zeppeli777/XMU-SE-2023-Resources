import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  AlignmentType,
  BorderStyle,
  Document,
  Footer,
  HeadingLevel,
  Packer,
  PageNumber,
  Paragraph,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} from "docx";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");
const outputDir = path.join(repoRoot, "outputs");
const markdownPath = path.join(__dirname, "course-report.md");
const docxPath = path.join(outputDir, "middleware-final-project-report.docx");

function parseBlocks(markdown) {
  const blocks = [];
  let codeLines = null;
  let orderedListIndex = 0;
  let previousType = null;
  for (const raw of markdown.split(/\r?\n/)) {
    if (raw.trim().startsWith("```")) {
      if (codeLines === null) {
        codeLines = [];
      } else {
        blocks.push({ type: "diagram", lines: codeLines });
        previousType = "diagram";
        codeLines = null;
      }
      continue;
    }
    if (codeLines !== null) {
      codeLines.push(raw);
      continue;
    }
    const line = raw.trim();
    if (!line || line.startsWith("# ")) continue;
    if (line.startsWith("## ")) {
      blocks.push({ type: "h2", text: line.slice(3) });
      previousType = "h2";
      continue;
    }
    if (line.startsWith("### ")) {
      blocks.push({ type: "h3", text: line.slice(4) });
      previousType = "h3";
      continue;
    }
    if (/^\d+\.\s+/.test(line)) {
      if (previousType !== "ol") orderedListIndex += 1;
      blocks.push({
        type: "ol",
        text: line.replace(/^\d+\.\s+/, ""),
        numberingReference: `report-numbering-${orderedListIndex}`,
      });
      previousType = "ol";
      continue;
    }
    if (line.startsWith("- ")) {
      blocks.push({ type: "ul", text: line.slice(2) });
      previousType = "ul";
      continue;
    }
    const type = /^图\s*\d+/.test(line) ? "figure-caption" : "p";
    blocks.push({ type, text: line });
    previousType = type;
  }
  return blocks;
}

function diagramParagraph(lines) {
  const children = [];
  lines.forEach((line, index) => {
    children.push(
      new TextRun({
        text: line || " ",
        break: index === 0 ? 0 : 1,
        font: "Cascadia Mono",
        size: 17,
        color: "334155",
      })
    );
  });

  return new Paragraph({
    spacing: { before: 60, after: 160, line: 240 },
    indent: { left: 180, right: 180 },
    keepLines: true,
    shading: { fill: "F8FAFC" },
    border: {
      top: { color: "CBD5E1", style: BorderStyle.SINGLE, size: 4 },
      bottom: { color: "CBD5E1", style: BorderStyle.SINGLE, size: 4 },
      left: { color: "0F766E", style: BorderStyle.SINGLE, size: 12 },
      right: { color: "CBD5E1", style: BorderStyle.SINGLE, size: 4 },
    },
    children,
  });
}

function bodyParagraph(text) {
  return new Paragraph({
    spacing: { after: 140, line: 360 },
    alignment: AlignmentType.JUSTIFIED,
    indent: { firstLine: 420 },
    children: [
      new TextRun({
        text,
        font: "Cambria",
        size: 22,
      }),
    ],
  });
}

async function main() {
  await fs.mkdir(outputDir, { recursive: true });
  const markdown = await fs.readFile(markdownPath, "utf8");
  const blocks = parseBlocks(markdown);
  const numberingReferences = [
    ...new Set(blocks.filter((block) => block.type === "ol").map((block) => block.numberingReference)),
  ];

  const headerTable = new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    borders: {
      top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      bottom: { style: BorderStyle.SINGLE, size: 12, color: "0F766E" },
      left: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      insideHorizontal: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      insideVertical: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
    },
    rows: [
      new TableRow({
        children: [
          new TableCell({
            borders: {
              top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
              bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
              left: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
              right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
            },
            children: [
              new Paragraph({
                spacing: { after: 120 },
                children: [
                  new TextRun({
                    text: "MIDDLEWARE FINAL PROJECT",
                    bold: true,
                    size: 18,
                    color: "0F766E",
                    font: "Aptos",
                  }),
                ],
              }),
              new Paragraph({
                spacing: { after: 180 },
                children: [
                  new TextRun({
                    text: "多 Agent 作业编排与人工审批中间件",
                    bold: true,
                    size: 34,
                    color: "111827",
                    font: "Microsoft YaHei",
                  }),
                ],
              }),
              new Paragraph({
                spacing: { after: 80 },
                children: [
                  new TextRun({
                    text: "面向课程作业自动完成场景的中间层平台设计与实现",
                    italics: false,
                    size: 22,
                    color: "475569",
                    font: "Microsoft YaHei",
                  }),
                ],
              }),
              new Paragraph({
                spacing: { after: 80 },
                children: [
                  new TextRun({
                    text: "课程：中间件技术    类型：体现中间件技术原理的软件设计与实现    技术栈：Go / TypeScript / React / ReactFlow",
                    size: 18,
                    color: "64748B",
                    font: "Microsoft YaHei",
                  }),
                ],
              }),
            ],
          }),
        ],
      }),
    ],
  });

  const introCallout = new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    borders: {
      top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      left: { style: BorderStyle.SINGLE, size: 18, color: "14B8A6" },
      right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      insideHorizontal: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
      insideVertical: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
    },
    rows: [
      new TableRow({
        children: [
          new TableCell({
            shading: { fill: "F0FDFA" },
            margins: { top: 120, bottom: 120, left: 180, right: 180 },
            children: [
              new Paragraph({
                spacing: { after: 0 },
                children: [
                  new TextRun({
                    text: "本文重点说明系统为什么属于中间件，以及它如何通过工作流编排、ReAct 执行、人工审批和工件管理支撑课程作业自动化。",
                    size: 20,
                    color: "115E59",
                    font: "Microsoft YaHei",
                  }),
                ],
              }),
            ],
          }),
        ],
      }),
    ],
  });

  const content = [
    headerTable,
    new Paragraph({ spacing: { after: 160 } }),
    introCallout,
    new Paragraph({ spacing: { after: 160 } }),
  ];

  for (const block of blocks) {
    if (block.type === "h2") {
      content.push(
        new Paragraph({
          heading: HeadingLevel.HEADING_1,
          spacing: { before: 220, after: 120 },
          keepNext: true,
          border: {
            bottom: { color: "CBD5E1", style: BorderStyle.SINGLE, size: 6 },
          },
          children: [new TextRun({ text: block.text, bold: true, size: 28, font: "Microsoft YaHei", color: "0F172A" })],
        })
      );
    } else if (block.type === "h3") {
      content.push(
        new Paragraph({
          heading: HeadingLevel.HEADING_2,
          spacing: { before: 160, after: 100 },
          keepNext: true,
          children: [new TextRun({ text: block.text, bold: true, size: 24, font: "Microsoft YaHei", color: "0F172A" })],
        })
      );
    } else if (block.type === "ul") {
      content.push(
        new Paragraph({
          spacing: { after: 80, line: 320 },
          bullet: { level: 0 },
          children: [new TextRun({ text: block.text, size: 22, font: "Microsoft YaHei", color: "1F2937" })],
        })
      );
    } else if (block.type === "ol") {
      content.push(
        new Paragraph({
          spacing: { after: 80, line: 320 },
          numbering: { reference: block.numberingReference, level: 0 },
          children: [new TextRun({ text: block.text, size: 22, font: "Microsoft YaHei", color: "1F2937" })],
        })
      );
    } else if (block.type === "diagram") {
      content.push(diagramParagraph(block.lines));
    } else if (block.type === "figure-caption") {
      content.push(
        new Paragraph({
          spacing: { before: 80, after: 80 },
          keepNext: true,
          children: [new TextRun({ text: block.text, size: 20, font: "Microsoft YaHei", color: "475569" })],
        })
      );
    } else {
      content.push(bodyParagraph(block.text));
    }
  }

  const doc = new Document({
    numbering: {
      config: numberingReferences.map((reference) => ({
          reference,
          levels: [
            {
              level: 0,
              format: "decimal",
              text: "%1.",
              alignment: AlignmentType.LEFT,
              style: {
                paragraph: {
                  indent: { left: 720, hanging: 360 },
                },
              },
            },
          ],
        })),
    },
    sections: [
      {
        properties: {
          page: {
            margin: {
              top: 1240,
              right: 1300,
              bottom: 1240,
              left: 1440,
            },
          },
        },
        footers: {
          default: new Footer({
            children: [
              new Paragraph({
                alignment: AlignmentType.CENTER,
                children: [
                  new TextRun({ text: "中间件课程大作业报告  |  第 " }),
                  PageNumber.CURRENT,
                  new TextRun({ text: " 页" }),
                ],
              }),
            ],
          }),
        },
        children: content,
      },
    ],
  });

  const buffer = await Packer.toBuffer(doc);
  await fs.writeFile(docxPath, buffer);
  console.log(JSON.stringify({ docxPath }, null, 2));
}

main().catch((error) => {
  console.error(error?.stack || error?.message || String(error));
  process.exit(1);
});
