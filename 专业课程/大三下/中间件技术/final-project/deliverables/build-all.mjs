import { execFile } from "node:child_process";
import path from "node:path";
import { promisify } from "node:util";
import { fileURLToPath } from "node:url";

const execFileAsync = promisify(execFile);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(__dirname, "..");

async function run(command, args, options = {}) {
  const result = await execFileAsync(command, args, {
    cwd: repoRoot,
    windowsHide: true,
    ...options,
  });
  return result.stdout.trim();
}

function parseTrailingJsonBlock(output) {
  const trimmed = output.trim();
  const start = trimmed.lastIndexOf("{");
  if (start < 0) {
    throw new Error(`No JSON object found in output:\n${trimmed}`);
  }
  const candidate = trimmed.slice(start);
  return JSON.parse(candidate);
}

async function main() {
  const source = await run("node", ["./deliverables/build-report-docx.mjs"]);
  const report = await run("powershell", [
    "-ExecutionPolicy",
    "Bypass",
    "-File",
    ".\\deliverables\\render-report-word.ps1",
  ]);

  const deck = await run("node", ["./deliverables/build-demo-deck.mjs"]);

  console.log(
    JSON.stringify(
      {
        reportSource: parseTrailingJsonBlock(source),
        report: parseTrailingJsonBlock(report),
        deck: parseTrailingJsonBlock(deck),
      },
      null,
      2
    )
  );
}

main().catch((error) => {
  console.error(error?.stderr || error?.stack || error?.message || String(error));
  process.exit(1);
});
