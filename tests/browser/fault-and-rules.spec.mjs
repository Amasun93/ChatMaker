import { execFileSync } from "node:child_process";
import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { expect, test } from "@playwright/test";

const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const runtimePython = join(repoRoot, ".chatmaker-runtime", "python", "python.exe");
const pyBin = process.env.CHATMAKER_TEST_PYTHON || (existsSync(runtimePython) ? runtimePython : (process.platform === "win32" ? "python" : "python3"));
const runtimeDir = join(repoRoot, "runtime");

function renderDemo(demoId, outPath) {
  execFileSync(pyBin, [
    "-m", "chatmaker.sim", "--demo", demoId, "--output", outPath, "--progress", "none",
  ], { env: { ...process.env, PYTHONPATH: runtimeDir } });
}

test("UNO R3 fault injection blocks LED on missing-gnd and recovers on normal", async ({ page, context }) => {
  const dir = mkdtempSync(join(tmpdir(), "cm-uno-"));
  try {
    const htmlPath = join(dir, "uno.html");
    renderDemo("uno-r3-button-led", htmlPath);
    await context.setOffline(true);
    await page.setViewportSize({ width: 390, height: 800 });
    await page.goto(pathToFileURL(htmlPath).href);

    await page.locator("#run").click();
    const button = page.getByRole("button", { name: "按住外接按钮" });
    await button.focus();
    await page.keyboard.down("Space");
    await expect(page.locator("#led")).toHaveAttribute("data-led", "on");
    await page.keyboard.up("Space");
    await expect(page.locator("#led")).toHaveAttribute("data-led", "off");

    await page.locator("#fault-select").selectOption("missing-gnd");
    await page.keyboard.down("Space");
    await expect(page.locator("#led")).toHaveAttribute("data-led", "off");
    await expect(page.locator("#status")).toContainText("GND");
    await page.keyboard.up("Space");

    await page.locator("#fault-select").selectOption("normal");
    await page.keyboard.down("Space");
    await expect(page.locator("#led")).toHaveAttribute("data-led", "on");
    await page.keyboard.up("Space");

    const diag = await page.evaluate(() => window.__CHATSIM_DIAG__.diagnose());
    expect(diag.boardFamily).toBe("uno-r3");
    expect(diag.boundaryNote.length).toBeGreaterThan(10);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("ESP32 knob-led triggers hazardous resistor and 5V overvoltage diagnostics", async ({ page, context }) => {
  const dir = mkdtempSync(join(tmpdir(), "cm-esp32-"));
  try {
    const htmlPath = join(dir, "esp32.html");
    renderDemo("esp32-devkit-knob-led", htmlPath);
    await context.setOffline(true);
    await page.setViewportSize({ width: 390, height: 800 });
    await page.goto(pathToFileURL(htmlPath).href);

    const slider = page.locator("#level");
    await expect(slider).toBeEnabled();
    await slider.fill("100");
    await expect(page.locator("#status")).toHaveText("LED 亮度 100%");

    await page.locator("#fault-select").selectOption("missing-resistor");
    await expect(page.locator("#status")).toContainText("330 Ω");
    await expect(page.locator("#lamp")).toHaveJSProperty("value", false);

    await page.locator("#fault-select").selectOption("adc-5v-overvoltage");
    await expect(page.locator("#status")).toContainText("3.3V");
    const diag = await page.evaluate(() => window.__CHATSIM_DIAG__.diagnose());
    expect(diag.boardFamily).toBe("esp32");
    expect(diag.hazardous).toBe(true);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("Starcore RGB lab shows channel swap and missing 3V3 faults causally", async ({ page, context }) => {
  const dir = mkdtempSync(join(tmpdir(), "cm-star-"));
  try {
    const htmlPath = join(dir, "starcore.html");
    renderDemo("starcore-rgb-lab", htmlPath);
    await context.setOffline(true);
    await page.setViewportSize({ width: 390, height: 800 });
    await page.goto(pathToFileURL(htmlPath).href);

    await page.locator("#hold").click();
    await expect(page.locator("#state")).toHaveText("灯已亮 · RGB 255 / 0 / 0");

    await page.locator("#fault-select").selectOption("rgb-missing-vcc");
    await expect(page.locator("#state")).toContainText("漏接 3V3");

    await page.locator("#fault-select").selectOption("rgb-channel-swap");
    await expect(page.locator("#state")).toContainText("0 / 0 / 255");

    const diag = await page.evaluate(() => window.__CHATSIM_DIAG__.diagnose());
    expect(diag.boardFamily).toBe("starcore");
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("ChatWeb mini-games expose deterministic window.__CM__ kernel for headless progression", async ({ page }) => {
  const dir = mkdtempSync(join(tmpdir(), "cm-web-"));
  try {
    execFileSync(pyBin, [
      "-c",
      `import json, pathlib
from chatmaker.web.generator import WebProjectRequest, generate_single_file
out = pathlib.Path(r"${dir}")
for g in ("reaction-rush", "dodge-collect", "drag-puzzle"):
    generate_single_file(WebProjectRequest("mini-game", g, "玩法测试", "开始", direction_id=g), out / f"{g}.html")`,
    ], { env: { ...process.env, PYTHONPATH: runtimeDir } });

    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));

    for (const [game, steps, expectedScore] of [
      ["reaction-rush", ["hit", "hit", ...Array(20).fill("tick")], 2],
      ["dodge-collect", ["left", "collect", "collect", "obstacle", ...Array(20).fill("tick")], 1],
      ["drag-puzzle", ["mismatch", "place:sun", "place:fish", "place:seed"], 3],
    ]) {
      await page.goto(pathToFileURL(join(dir, `${game}.html`)).href);
      const result = await page.evaluate(({ steps }) => {
        const init = window.__CM__.reset(1);
        let cur = init;
        for (const s of steps) cur = window.__CM__.step(s);
        return { init, cur, state: window.__CM__.state() };
      }, { steps });
      expect(result.init.phase).toBe("playing");
      expect(result.cur.score).toBe(expectedScore);
      expect(result.cur.phase).toBe("ended");
    }
    expect(errors).toEqual([]);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
