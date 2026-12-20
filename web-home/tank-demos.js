(() => {
  /* =========================================================
   * Demo A: ChatWeb — 赛博鱼缸网页控制端
   * ========================================================= */
  const webCanvas = document.getElementById("webTankCanvas");
  const webFeedBtn = document.getElementById("webFeedBtn");
  const webKnockBtn = document.getElementById("webKnockBtn");
  const webCountEl = document.getElementById("webInteractCount");
  const webThemeBtns = [...document.querySelectorAll("[data-web-theme]")];
  const webStatusText = document.getElementById("webStatusText");

  const WEB_THEMES = {
    deep: {
      top: "#0E2034",
      mid: "#0B1624",
      bot: "#161B22",
      wave: "#52C7F2",
      sand: "#8E7450",
      sandTop: "#B39366",
      seaweed: "#4CA370",
      label: "深海夜光",
    },
    sunny: {
      top: "#CBEBF7",
      mid: "#87CBE6",
      bot: "#4F9FC2",
      wave: "#FFFFFF",
      sand: "#DEC397",
      sandTop: "#F1DCBA",
      seaweed: "#3F9F6D",
      label: "浅海暖阳",
    },
    coral: {
      top: "#2D213D",
      mid: "#3E2647",
      bot: "#291A30",
      wave: "#F59BB3",
      sand: "#B8846D",
      sandTop: "#D9A48C",
      seaweed: "#57B596",
      label: "珊瑚派对",
    },
  };

  function setupWebTank() {
    if (!webCanvas) return;
    const ctx = webCanvas.getContext("2d");
    const W = webCanvas.width;
    const H = webCanvas.height;

    let themeKey = "deep";
    let interactCount = 0;
    let rippleTime = -10;
    let t = 0;
    let lastTs = performance.now();

    const pellets = [];
    const hearts = [];
    const fish = [
      { x: 96, y: 108, vx: 38, vy: 0, dir: 1, col: "#FF7F3E", fin: "#FFE1B8", s: 1.05 },
      { x: 280, y: 146, vx: -30, vy: 0, dir: -1, col: "#2CC9D8", fin: "#C1F7FA", s: 0.95 },
      { x: 192, y: 170, vx: 26, vy: 0, dir: 1, col: "#F6C244", fin: "#FFF0B8", s: 0.85 },
    ];

    function bumpCount(msg) {
      interactCount += 1;
      if (webCountEl) webCountEl.textContent = String(interactCount);
      if (webStatusText && msg) {
        webStatusText.textContent = msg;
        clearTimeout(bumpCount._timer);
        bumpCount._timer = setTimeout(() => {
          webStatusText.textContent = "运行中 · 已连接";
        }, 1800);
      }
    }

    function spawnHearts(count = 5) {
      rippleTime = t;
      for (let i = 0; i < count; i++) {
        hearts.push({
          x: 110 + Math.random() * 200,
          y: 150 + Math.random() * 44,
          vy: 28 + Math.random() * 20,
          life: 1.0,
          phase: Math.random() * 6,
          size: 3.5 + Math.random() * 1.5,
        });
      }
    }

    function spawnFeed() {
      for (let i = 0; i < 5; i++) {
        pellets.push({
          x: 80 + i * 60 + (Math.random() - 0.5) * 28,
          y: 44 + Math.random() * 10,
          vy: 24 + Math.random() * 14,
          alive: true,
        });
      }
      bumpCount("已投喂鱼粮");
    }

    webFeedBtn?.addEventListener("click", spawnFeed);
    webKnockBtn?.addEventListener("click", () => {
      spawnHearts(6);
      bumpCount("收到敲击 · 冒爱心");
    });

    webThemeBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = btn.getAttribute("data-web-theme");
        if (!next || !WEB_THEMES[next]) return;
        themeKey = next;
        webThemeBtns.forEach((b) => {
          const on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", String(on));
        });
        bumpCount(`已切换：${WEB_THEMES[next].label}`);
      });
    });

    function drawHeart(x, y, sz, color, alpha) {
      ctx.globalAlpha = alpha;
      ctx.fillStyle = color;
      ctx.fillRect(x - sz, y - sz, sz, sz);
      ctx.fillRect(x + sz * 0.25, y - sz, sz, sz);
      ctx.fillRect(x - sz * 1.5, y - sz * 0.15, sz * 3, sz * 1.1);
      ctx.fillRect(x - sz, y + sz * 0.9, sz * 2, sz * 0.85);
      ctx.fillRect(x - sz * 0.4, y + sz * 1.7, sz * 0.8, sz * 0.65);
      ctx.globalAlpha = 1;
    }

    function frame(now) {
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;
      t += dt;

      const th = WEB_THEMES[themeKey] || WEB_THEMES.deep;

      // Water gradient
      const bg = ctx.createLinearGradient(0, 0, 0, H);
      bg.addColorStop(0, th.top);
      bg.addColorStop(0.65, th.mid);
      bg.addColorStop(1, th.bot);
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Wave line (stronger amplitude right after knock)
      const rippleBoost = Math.max(0, 1 - (t - rippleTime) * 0.9);
      ctx.strokeStyle = th.wave;
      ctx.lineWidth = 3;
      ctx.beginPath();
      for (let x = 0; x <= W; x += 8) {
        const amp = 3.2 + rippleBoost * 8.5;
        const y = 38 + Math.sin(x * 0.042 + t * (2.5 + rippleBoost * 4)) * amp;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Sand bed
      ctx.fillStyle = th.sand;
      ctx.fillRect(0, H - 38, W, 38);
      ctx.fillStyle = th.sandTop;
      ctx.fillRect(0, H - 42, W, 6);

      // Seaweed
      ctx.fillStyle = th.seaweed;
      [34, 48, W - 52, W - 36].forEach((sx, idx) => {
        for (let seg = 0; seg < 6; seg++) {
          const sway = Math.sin(t * 2.1 + seg * 0.55 + idx) * 3.5;
          ctx.fillRect(sx + sway, H - 48 - seg * 9, 6, 8);
        }
      });

      // Tiny decor castle / sponge & star
      ctx.fillStyle = "#E8C547";
      ctx.fillRect(118, H - 62, 16, 20);
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(121, H - 58, 3, 3);
      ctx.fillRect(128, H - 58, 3, 3);

      ctx.fillStyle = "#EB87A2";
      ctx.fillRect(W - 134, H - 58, 13, 16);
      ctx.fillRect(W - 131, H - 62, 7, 4);

      // Pellets update
      pellets.forEach((p) => {
        if (!p.alive) return;
        p.y += p.vy * dt;
        if (p.y > H - 46) {
          p.y = H - 46;
          p.vy = 0;
        }
        ctx.fillStyle = "#F5B841";
        ctx.fillRect(p.x - 3, p.y - 3, 6, 6);
        ctx.fillStyle = "#FFE6A3";
        ctx.fillRect(p.x - 2, p.y - 2, 2, 2);
      });

      // Fish seek nearest pellet if available
      fish.forEach((f) => {
        let target = null;
        let bestDist = Infinity;
        for (const p of pellets) {
          if (!p.alive) continue;
          const dist = Math.hypot(p.x - f.x, p.y - f.y);
          if (dist < bestDist) {
            bestDist = dist;
            target = p;
          }
        }
        if (target && bestDist < 220) {
          const dx = target.x - f.x;
          const dy = target.y - f.y;
          const len = Math.max(bestDist, 1);
          f.x += (dx / len) * 68 * dt;
          f.y += (dy / len) * 52 * dt;
          f.dir = dx >= 0 ? 1 : -1;
          if (bestDist < 16) {
            target.alive = false;
            hearts.push({ x: f.x, y: f.y - 14, vy: 28, life: 1, phase: 0, size: 3 });
          }
        } else {
          f.x += f.vx * dt;
          if (f.x > W - 36) {
            f.x = W - 36;
            f.vx = -Math.abs(f.vx);
            f.dir = -1;
          } else if (f.x < 36) {
            f.x = 36;
            f.vx = Math.abs(f.vx);
            f.dir = 1;
          }
          f.y += Math.sin(t * 2.5 + f.s * 5) * 10 * dt;
          f.y = Math.max(70, Math.min(H - 68, f.y));
        }

        ctx.save();
        ctx.translate(f.x, f.y);
        ctx.scale(f.dir * f.s, f.s);
        ctx.fillStyle = f.col;
        ctx.fillRect(-11, -6, 22, 12);
        ctx.fillRect(-7, -9, 14, 3);
        ctx.fillRect(-7, 6, 14, 3);
        ctx.fillStyle = f.fin;
        ctx.fillRect(-17, -5, 6, 10);
        ctx.fillStyle = "#FFFFFF";
        ctx.fillRect(5, -3, 4, 4);
        ctx.fillStyle = "#111827";
        ctx.fillRect(7, -2, 2, 2);
        ctx.restore();
      });

      // Prune eaten pellets
      for (let i = pellets.length - 1; i >= 0; i--) {
        if (!pellets[i].alive) pellets.splice(i, 1);
      }

      // Hearts
      for (let i = hearts.length - 1; i >= 0; i--) {
        const h = hearts[i];
        h.y -= h.vy * dt;
        h.x += Math.sin(t * 4 + h.phase) * 12 * dt;
        h.life -= dt * 0.45;
        if (h.life <= 0) {
          hearts.splice(i, 1);
          continue;
        }
        drawHeart(h.x, h.y, h.size, "#F472B6", Math.max(0, h.life));
      }

      // Bubbles
      ctx.fillStyle = themeKey === "sunny" ? "rgba(255,255,255,0.65)" : "rgba(186,230,253,0.45)";
      for (let i = 0; i < 6; i++) {
        const bx = 54 + i * 62;
        const by = H - 52 - ((t * 28 + i * 44) % (H - 96));
        ctx.fillRect(bx, by, 3, 3);
      }

      requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
  }

  /* =========================================================
   * Demo B: ChatSim — 赛博鱼缸浏览器数字孪生仿真
   * ========================================================= */
  const simCanvas = document.getElementById("simScreenCanvas");
  const simKnockBtn = document.getElementById("simKnockBtn");
  const simLightSlider = document.getElementById("simLightSlider");
  const simLuxLabel = document.getElementById("simLuxLabel");
  const simModePill = document.getElementById("simModePill");
  const simSerialLog = document.getElementById("simSerialLog");
  const simLedDot = document.getElementById("simLedDot");
  const pulseImu = document.getElementById("pulseImu");
  const pulseDisp = document.getElementById("pulseDisp");

  function formatTs() {
    const d = new Date();
    const mm = String(d.getMinutes()).padStart(2, "0");
    const ss = String(d.getSeconds()).padStart(2, "0");
    const cs = String(Math.floor(d.getMilliseconds() / 10)).padStart(2, "0");
    return `${mm}:${ss}.${cs}`;
  }

  function setupSimTank() {
    if (!simCanvas) return;
    const ctx = simCanvas.getContext("2d");
    const W = simCanvas.width;
    const H = simCanvas.height;

    let brightness = 0.85;
    let t = 0;
    let lastTs = performance.now();
    const hearts = [];
    const logs = [
      "[boot] ESP32-Mosaico sim ready",
      "[imu ] BMI270 IRQ armed on GPIO14",
    ];
    const fish = [
      { x: 46, y: 58, vx: 22, dir: 1, col: "#FF7D3B" },
      { x: 108, y: 84, vx: -17, dir: -1, col: "#2CC9D8" },
    ];

    function pushLog(line) {
      logs.push(`[${formatTs()}] ${line}`);
      while (logs.length > 3) logs.shift();
      if (simSerialLog) {
        simSerialLog.textContent = logs.join("\n");
      }
    }

    function triggerPulse(el) {
      if (!el) return;
      el.classList.remove("is-firing");
      void el.getBoundingClientRect();
      el.classList.add("is-firing");
    }

    function flashLed() {
      if (!simLedDot) return;
      simLedDot.classList.add("is-flash");
      setTimeout(() => simLedDot.classList.remove("is-flash"), 480);
    }

    function applyLight(valPct) {
      brightness = Math.max(0.18, valPct / 100);
      const lux = Math.round(valPct * 4.2);
      const isNight = valPct < 38;
      if (simLuxLabel) simLuxLabel.textContent = `${lux} lux`;
      if (simModePill) {
        simModePill.textContent = isNight ? "夜间护眼休眠" : "日间活跃";
        simModePill.classList.toggle("is-night", isNight);
      }
    }

    simKnockBtn?.addEventListener("click", () => {
      const g = (1.85 + Math.random() * 0.65).toFixed(2);
      triggerPulse(pulseImu);
      setTimeout(() => {
        triggerPulse(pulseDisp);
        flashLed();
        for (let i = 0; i < 4; i++) {
          hearts.push({
            x: 42 + Math.random() * 76,
            y: 78 + Math.random() * 24,
            vy: 24 + Math.random() * 14,
            life: 1,
          });
        }
      }, 220);
      pushLog(`IMU_IRQ g=${g} -> hearts()`);
    });

    let lastLogBucket = Math.round(Number(simLightSlider?.value || 85) / 25);
    simLightSlider?.addEventListener("input", () => {
      const v = Number(simLightSlider.value);
      applyLight(v);
      const bucket = Math.round(v / 25);
      if (bucket !== lastLogBucket) {
        lastLogBucket = bucket;
        const mode = v < 38 ? "sleep" : "active";
        pushLog(`LUX=${Math.round(v * 4.2)} pwm=${v}% (${mode})`);
      }
    });

    applyLight(Number(simLightSlider?.value || 85));
    if (simSerialLog) simSerialLog.textContent = logs.join("\n");

    function frame(now) {
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;
      const isNight = brightness < 0.38;
      const speedMul = isNight ? 0.42 : 1.0;
      t += dt * speedMul;

      ctx.fillStyle = "#0B1117";
      ctx.fillRect(0, 0, W, H);

      // Wave
      ctx.strokeStyle = isNight ? "#2B6F8A" : "#4FD1F0";
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (let x = 0; x <= W; x += 6) {
        const y = 26 + Math.sin(x * 0.06 + t * 2.6) * 2.5;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Sand
      ctx.fillStyle = "#7D6644";
      ctx.fillRect(0, H - 22, W, 22);

      // Fish
      fish.forEach((f) => {
        f.x += f.vx * speedMul * dt;
        if (f.x > W - 20) {
          f.x = W - 20;
          f.vx = -Math.abs(f.vx);
          f.dir = -1;
        } else if (f.x < 20) {
          f.x = 20;
          f.vx = Math.abs(f.vx);
          f.dir = 1;
        }
        const fy = f.y + Math.sin(t * 3 + f.x * 0.05) * 3;
        ctx.save();
        ctx.translate(f.x, fy);
        ctx.scale(f.dir, 1);
        ctx.fillStyle = f.col;
        ctx.fillRect(-8, -5, 16, 10);
        ctx.fillRect(-13, -4, 5, 8);
        ctx.fillStyle = "#FFFFFF";
        ctx.fillRect(3, -2, 3, 3);
        ctx.restore();
      });

      // Hearts
      for (let i = hearts.length - 1; i >= 0; i--) {
        const h = hearts[i];
        h.y -= h.vy * dt;
        h.life -= dt * 0.65;
        if (h.life <= 0) {
          hearts.splice(i, 1);
          continue;
        }
        ctx.globalAlpha = Math.max(0, h.life);
        ctx.fillStyle = "#F472B6";
        ctx.fillRect(h.x - 4, h.y - 4, 3, 3);
        ctx.fillRect(h.x + 1, h.y - 4, 3, 3);
        ctx.fillRect(h.x - 5, h.y - 1, 10, 4);
        ctx.fillRect(h.x - 3, h.y + 3, 6, 3);
        ctx.globalAlpha = 1;
      }

      // Dimming overlay simulating IPS backlight PWM
      const dimAlpha = Math.max(0, (1 - brightness) * 0.68);
      if (dimAlpha > 0.01) {
        ctx.fillStyle = `rgba(6, 9, 13, ${dimAlpha.toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }

      requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
  }

  setupWebTank();
  setupSimTank();
})();
