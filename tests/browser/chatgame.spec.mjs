import { expect, test } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const CHASSIS_IDS = [
  "conveyor-sort",
  "circuit-flow",
  "balance-scale",
  "timing-wave",
  "card-duel",
  "tower-guard",
];

let workDir = "";

function captureErrors(page) {
  const errors = [];
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(`console: ${message.text()}`);
  });
  page.on("pageerror", (error) => errors.push(`page: ${error.message}`));
  return errors;
}

test.beforeAll(() => {
  workDir = mkdtempSync(join(tmpdir(), "chatgame-pw-"));
  const localPy = resolve(".chatmaker-runtime/python/python.exe");
  const py = process.env.CHATMAKER_TEST_PYTHON || (existsSync(localPy) ? localPy : (process.platform === "win32" ? "python" : "python3"));
  const env = { ...process.env, PYTHONPATH: resolve("runtime") };

  const script = `
from pathlib import Path
from chatmaker.game import KnowledgeGameBrief, generate_knowledge_game
import sys
out_dir = Path(sys.argv[1])
styles = ["cozy-pixel", "ink-notebook", "neon-lab", "clay-board"]
for idx, cid in enumerate(["conveyor-sort", "circuit-flow", "balance-scale", "timing-wave", "card-duel", "tower-guard"]):
    brief = KnowledgeGameBrief(
        title=f"{cid} 关卡",
        topic=f"{cid} 学科定律",
        role_verb="操作核心规则控件",
        normal_rule="按照核心定律执行可得高分与连击",
        misconception_trap="盲从直觉误区会引发反噬扣减稳态",
        chassis_id=cid,
        style_id=styles[idx % len(styles)],
    )
    generate_knowledge_game(brief, out_dir / f"{cid}.html", verify=False)
`;
  execFileSync(py, ["-c", script, workDir], { env, stdio: "pipe" });
});

test.afterAll(() => {
  if (workDir) {
    rmSync(workDir, { recursive: true, force: true });
  }
});

test.beforeEach(async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
});

for (const chassisId of CHASSIS_IDS) {
  test(`chassis ${chassisId} renders cleanly on mobile and passes __CM__ + trap ablation`, async ({ page }) => {
    const errors = captureErrors(page);
    const htmlPath = join(workDir, `${chassisId}.html`);
    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: "load" });

    // No horizontal overflow at 390px phone width
    const fitsPhone = await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth
    );
    expect(fitsPhone).toBe(true);

    // Touch button target >= 44px height & inside viewport
    const ruleBtn = page.locator("#btn-rule");
    const bounds = await ruleBtn.boundingBox();
    expect(bounds).not.toBeNull();
    expect(bounds.height).toBeGreaterThanOrEqual(44);
    expect(bounds.x + bounds.width).toBeLessThanOrEqual(390);

    // Deterministic __CM__ contract: normal rule hit + misconception trap failure feedback
    const outcome = await page.evaluate(() => {
      const cm = window.__CM__;
      const init = cm.reset(1);
      const actions = cm.legalActions();
      const afterNormal = cm.step(actions[0]);
      const afterTrap = cm.step(actions[2]);
      return {
        specialist: cm.specialist,
        chassisId: cm.chassisId,
        initPhase: init.phase,
        normalScore: afterNormal.score,
        normalHits: afterNormal.normalHits,
        trapIntegrity: afterTrap.integrity,
        trapHits: afterTrap.trapHits,
        ablation: cm.ablationReport(),
        feedbackText: document.getElementById("feedback-text").textContent,
      };
    });

    expect(outcome.specialist).toBe("chatgame");
    expect(outcome.chassisId).toBe(chassisId);
    expect(outcome.initPhase).toBe("playing");
    expect(outcome.normalScore).toBeGreaterThan(0);
    expect(outcome.normalHits).toBe(1);
    expect(outcome.trapIntegrity).toBeLessThan(3);
    expect(outcome.trapHits).toBe(1);
    expect(outcome.ablation.normalRuleVerified).toBe(true);
    expect(outcome.ablation.misconceptionTrapVerified).toBe(true);
    expect(outcome.feedbackText).toContain("误区反噬");
    expect(errors).toEqual([]);
  });
}

test("Study Buddy host shell receives postMessage telemetry when embedded", async ({ page }) => {
  const errors = captureErrors(page);
  const childHtml = readFileSync(join(workDir, "circuit-flow.html"), "utf-8");

  await page.setContent(`
    <!doctype html>
    <html><body>
      <script>
        window.__telemetry = [];
        window.addEventListener('message', (e) => {
          if (e.data && e.data.type === 'chatgame:telemetry') {
            window.__telemetry.push(e.data);
          }
        });
      </script>
      <iframe id="game-frame" style="width:100%;height:700px;border:0;"></iframe>
    </body></html>
  `);

  await page.evaluate((src) => {
    document.getElementById("game-frame").srcdoc = src;
  }, childHtml);

  const frame = page.frameLocator("#game-frame");
  await frame.locator("#btn-rule").click();
  await frame.locator("#btn-trap").click();

  await expect
    .poll(() => page.evaluate(() => window.__telemetry.length))
    .toBeGreaterThanOrEqual(2);

  const events = await page.evaluate(() => window.__telemetry);
  expect(events[0].specialist).toBe("chatgame");
  expect(events[0].chassisId).toBe("circuit-flow");
  expect(events[0].outcome).toBe("normal_hit");
  expect(events[1].outcome).toBe("misconception_hit");
  expect(errors).toEqual([]);
});
