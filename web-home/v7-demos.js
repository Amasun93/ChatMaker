(() => {
  /* =====================================================================
   * ChatMaker V7 — Live Interactive 3-Tier Showcases (Zero External CDN)
   * 1A: Pomodoro Timer + WebAudio Ambient Noise Synthesizer
   * 1B: Parallel Circuit Overload 60s Physics Mini-Game
   * 2 : ESP32 Desk Do-Not-Disturb Sign + Fault Injection Diagnostics
   * 3 : Playable Desk Agree Button PCB + Enclosure Toggle + Back Flip
   * 4 : Flagship Cyber Fish Tank tab switcher (Video / Real STL / WASM)
   * ===================================================================== */

  // Shared WebAudio helper
  let audioCtx = null;
  function getAudio() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!audioCtx) audioCtx = new AC();
    if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
    return audioCtx;
  }

  function playTone(freq, dur = 0.08, vol = 0.05, type = "triangle") {
    const ctx = getAudio();
    if (!ctx) return;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    g.gain.setValueAtTime(vol, ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + dur);
    osc.connect(g);
    g.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + dur);
  }

  /* ---------------- Tier 1 Tab Switch ---------------- */
  const t1TabPomo = document.getElementById("t1TabPomo");
  const t1TabGame = document.getElementById("t1TabGame");
  const t1PanelPomo = document.getElementById("t1PanelPomo");
  const t1PanelGame = document.getElementById("t1PanelGame");
  function switchT1(mode) {
    const isPomo = mode === "pomo";
    t1TabPomo?.classList.toggle("is-active", isPomo);
    t1TabPomo?.setAttribute("aria-selected", String(isPomo));
    t1TabGame?.classList.toggle("is-active", !isPomo);
    t1TabGame?.setAttribute("aria-selected", String(!isPomo));
    if (t1PanelPomo) t1PanelPomo.hidden = !isPomo;
    if (t1PanelGame) t1PanelGame.hidden = isPomo;
  }
  t1TabPomo?.addEventListener("click", () => switchT1("pomo"));
  t1TabGame?.addEventListener("click", () => switchT1("game"));

  /* ---------------- Tier 1A: Pomodoro + Ambient Noise ---------------- */
  const RING_CIRC = 2 * Math.PI * 94;
  let pomoTotal = 1500;
  let pomoLeft = 1500;
  let pomoRunning = false;
  let pomoDone = 0;
  let pomoTimer = null;

  const pomoTimeText = document.getElementById("pomoTimeText");
  const pomoStateText = document.getElementById("pomoStateText");
  const pomoRingFill = document.getElementById("pomoRingFill");
  const pomoToggleBtn = document.getElementById("pomoToggleBtn");
  const pomoResetBtn = document.getElementById("pomoResetBtn");
  const pomoDoneCount = document.getElementById("pomoDoneCount");

  function renderPomo() {
    const m = String(Math.floor(pomoLeft / 60)).padStart(2, "0");
    const s = String(pomoLeft % 60).padStart(2, "0");
    if (pomoTimeText) pomoTimeText.textContent = `${m}:${s}`;
    if (pomoRingFill) {
      const ratio = pomoTotal > 0 ? pomoLeft / pomoTotal : 0;
      pomoRingFill.style.strokeDashoffset = String(RING_CIRC * (1 - ratio));
    }
    if (pomoToggleBtn) pomoToggleBtn.textContent = pomoRunning ? "暂停计时" : (pomoLeft < pomoTotal && pomoLeft > 0 ? "继续专注" : "开始专注");
  }

  function stopPomo() {
    pomoRunning = false;
    if (pomoTimer) { clearInterval(pomoTimer); pomoTimer = null; }
  }

  pomoToggleBtn?.addEventListener("click", () => {
    if (pomoRunning) {
      stopPomo();
      if (pomoStateText) pomoStateText.textContent = "已暂停";
      renderPomo();
      return;
    }
    if (pomoLeft <= 0) pomoLeft = pomoTotal;
    pomoRunning = true;
    if (pomoStateText) pomoStateText.textContent = "专注进行中";
    playTone(587, 0.09, 0.04);
    pomoTimer = setInterval(() => {
      pomoLeft = Math.max(0, pomoLeft - 1);
      if (pomoLeft === 0) {
        stopPomo();
        pomoDone += 1;
        if (pomoDoneCount) pomoDoneCount.textContent = String(pomoDone);
        if (pomoStateText) pomoStateText.textContent = "本轮完成 ✓";
        playTone(880, 0.25, 0.06);
        window.__cmToast?.("完成一轮专注，起来活动一下");
      }
      renderPomo();
    }, 1000);
    renderPomo();
  });

  pomoResetBtn?.addEventListener("click", () => {
    stopPomo();
    pomoLeft = pomoTotal;
    if (pomoStateText) pomoStateText.textContent = "准备开始";
    renderPomo();
  });

  document.querySelectorAll("[data-pomo-sec]").forEach((btn) => {
    btn.addEventListener("click", () => {
      stopPomo();
      document.querySelectorAll("[data-pomo-sec]").forEach((b) => b.classList.toggle("is-active", b === btn));
      pomoTotal = Number(btn.getAttribute("data-pomo-sec") || 1500);
      pomoLeft = pomoTotal;
      if (pomoStateText) pomoStateText.textContent = "准备开始";
      renderPomo();
    });
  });

  // WebAudio White/Brown Noise
  let noiseNode = null;
  let noiseGain = null;
  let noiseMode = "off";
  const noiseVol = document.getElementById("noiseVol");
  const noiseVolOut = document.getElementById("noiseVolOut");

  function stopNoise() {
    if (noiseNode) {
      try { noiseNode.stop(); noiseNode.disconnect(); } catch (_) {}
      noiseNode = null;
    }
    noiseGain = null;
  }

  function startNoise(mode) {
    stopNoise();
    noiseMode = mode;
    if (mode === "off") return;
    const ctx = getAudio();
    if (!ctx) return;
    const len = ctx.sampleRate * 2;
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < len; i++) {
      const white = Math.random() * 2 - 1;
      if (mode === "warm") {
        last = (last + 0.03 * white) / 1.03;
        data[i] = last * 3.0;
      } else {
        last = (last + 0.14 * white) / 1.14;
        data[i] = (white * 0.35 + last * 1.4);
      }
    }
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    const filter = ctx.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = mode === "rain" ? 1850 : 620;
    const g = ctx.createGain();
    g.gain.value = (Number(noiseVol?.value || 35) / 100) * 0.18;
    src.connect(filter);
    filter.connect(g);
    g.connect(ctx.destination);
    src.start();
    noiseNode = src;
    noiseGain = g;
  }

  document.querySelectorAll("[data-noise]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-noise]").forEach((b) => b.classList.toggle("is-active", b === btn));
      startNoise(btn.getAttribute("data-noise") || "off");
    });
  });

  noiseVol?.addEventListener("input", () => {
    const v = Number(noiseVol.value || 0);
    if (noiseVolOut) noiseVolOut.textContent = `${v}%`;
    if (noiseGain) noiseGain.gain.value = (v / 100) * 0.18;
  });

  renderPomo();

  /* ---------------- Tier 1B: Circuit Overload 60s Game ---------------- */
  const BRANCHES = [
    { amp: 0.85, pts: 2 },
    { amp: 0.95, pts: 3 },
    { amp: 1.25, pts: 5 },
  ];
  let cgOn = [true, false, false];
  let cgActive = false;
  let cgTripped = false;
  let cgLeft = 60;
  let cgScore = 0;
  let cgTimer = null;

  const cgTimeEl = document.getElementById("cgTime");
  const cgScoreEl = document.getElementById("cgScore");
  const cgCurrentEl = document.getElementById("cgCurrent");
  const cgStatusEl = document.getElementById("cgStatus");
  const cgMeterFill = document.getElementById("cgMeterFill");
  const cgResistor = document.getElementById("cgResistor");
  const cgResOut = document.getElementById("cgResOut");
  const cgTip = document.getElementById("cgTip");
  const cgStartBtn = document.getElementById("cgStartBtn");
  const cgResetBtn = document.getElementById("cgResetBtn");

  function calcCurrent() {
    const raw = BRANCHES.reduce((acc, b, idx) => acc + (cgOn[idx] ? b.amp : 0), 0);
    const resOhms = (Number(cgResistor?.value || 20) / 10);
    const factor = Math.max(0.58, 1 - resOhms * 0.042);
    return +(raw * factor).toFixed(2);
  }

  function renderGame() {
    const resOhms = (Number(cgResistor?.value || 20) / 10);
    if (cgResOut) cgResOut.textContent = `${resOhms.toFixed(1)}Ω`;
    const cur = calcCurrent();
    if (cgTimeEl) cgTimeEl.textContent = `${cgLeft}s`;
    if (cgScoreEl) cgScoreEl.textContent = String(cgScore);
    if (cgCurrentEl) {
      cgCurrentEl.textContent = `${cur.toFixed(2)}A`;
      cgCurrentEl.classList.toggle("is-safe", cur <= 2.0 && !cgTripped);
      cgCurrentEl.classList.toggle("is-danger", cur > 2.0 || cgTripped);
    }
    if (cgStatusEl) {
      cgStatusEl.textContent = cgTripped ? "已跳闸" : (cgActive ? "供电中" : "待机");
      cgStatusEl.classList.toggle("is-danger", cgTripped);
      cgStatusEl.classList.toggle("is-safe", !cgTripped);
    }
    if (cgMeterFill) {
      cgMeterFill.style.width = `${Math.min(100, (cur / 3.0) * 100)}%`;
      cgMeterFill.style.background = cur > 2.0 ? "#B91C1C" : (cur > 1.7 ? "#D97706" : "#15803D");
    }
    document.querySelectorAll("[data-branch]").forEach((btn) => {
      const idx = Number(btn.getAttribute("data-branch"));
      btn.classList.toggle("is-on", !cgTripped && cgOn[idx]);
    });
  }

  function checkTrip() {
    const cur = calcCurrent();
    if (cur > 2.0 && !cgTripped) {
      cgTripped = true;
      cgActive = false;
      if (cgTimer) { clearInterval(cgTimer); cgTimer = null; }
      playTone(180, 0.25, 0.08, "sawtooth");
      if (cgTip) cgTip.textContent = `总电流飙到 ${cur.toFixed(2)}A，超过 2.0A 保险丝熔断！先关掉一条高功率支路或调高限流电阻，再点「复位保险丝」。`;
    }
    renderGame();
  }

  document.querySelectorAll("[data-branch]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.getAttribute("data-branch"));
      cgOn[idx] = !cgOn[idx];
      playTone(cgOn[idx] ? 520 : 340, 0.06, 0.03);
      checkTrip();
    });
  });

  cgResistor?.addEventListener("input", checkTrip);

  cgStartBtn?.addEventListener("click", () => {
    if (cgTripped) { window.__cmToast?.("先点复位保险丝再开始"); return; }
    if (cgActive) return;
    cgActive = true;
    cgLeft = 60;
    cgScore = 0;
    if (cgTip) cgTip.textContent = "挑战开始！尽量让更多电器安全运行，守住 2.0A 红线。";
    cgTimer = setInterval(() => {
      const cur = calcCurrent();
      if (cur > 2.0) { checkTrip(); return; }
      cgScore += BRANCHES.reduce((acc, b, idx) => acc + (cgOn[idx] ? b.pts : 0), 0);
      cgLeft = Math.max(0, cgLeft - 1);
      if (cgLeft === 0) {
        cgActive = false;
        clearInterval(cgTimer);
        cgTimer = null;
        if (cgTip) cgTip.textContent = `挑战结束！你的最终稳态得分：${cgScore} 分。`;
        playTone(784, 0.22, 0.05);
      }
      renderGame();
    }, 1000);
    renderGame();
  });

  cgResetBtn?.addEventListener("click", () => {
    if (cgTimer) { clearInterval(cgTimer); cgTimer = null; }
    cgActive = false;
    cgTripped = false;
    cgLeft = 60;
    cgScore = 0;
    cgOn = [true, false, false];
    if (cgResistor) cgResistor.value = "20";
    if (cgTip) cgTip.textContent = "保险丝已复位，电流恢复安全范围。可以重新开始挑战。";
    renderGame();
  });

  renderGame();

  /* ---------------- Tier 2: MCU Desk Sign & Fault Injection ---------------- */
  const MCU_MODES = [
    { id: "focus", label: "工作中 · 欢迎沟通", glow: "#22C55E", sub: "GPIO18 柔绿常亮" },
    { id: "dnd", label: "开会中 · 请勿打扰", glow: "#E85D2A", sub: "GPIO18 暖红常亮" },
    { id: "off", label: "暂时离开 · 已熄灭", glow: "#52525B", sub: "GPIO18 低电平待机" },
  ];
  let mcuModeIdx = 0;
  let mcuFault = "normal";
  const deskSign = document.getElementById("deskSign");
  const dsDot = document.getElementById("dsDot");
  const dsGlow = document.getElementById("dsGlow");
  const dsLabel = document.getElementById("dsLabel");
  const dsSub = document.getElementById("dsSub");
  const sitMinutes = document.getElementById("sitMinutes");
  const sitMinutesOut = document.getElementById("sitMinutesOut");
  const mcuDiagBox = document.getElementById("mcuDiagBox");

  function renderMcu() {
    const mins = Number(sitMinutes?.value || 20);
    if (sitMinutesOut) sitMinutesOut.textContent = `${mins} 分钟`;
    const mode = MCU_MODES[mcuModeIdx];
    const sitAlert = mcuFault === "normal" && mins >= 45;
    deskSign?.classList.toggle("is-sit-alert", sitAlert);

    if (mcuFault === "missing-gnd") {
      if (dsDot) dsDot.style.background = "#52525B";
      if (dsGlow) { dsGlow.style.background = "#3F3F46"; dsGlow.style.boxShadow = "none"; }
      if (dsLabel) dsLabel.textContent = "灯牌无反应（未共地）";
      if (dsSub) dsSub.textContent = "GND 断路 · 按键信号无法构成闭合回路";
      if (mcuDiagBox) {
        mcuDiagBox.classList.add("is-err");
        mcuDiagBox.innerHTML = "<strong>故障定位：GND 回路断开</strong><p>电源和灯带必须和开发板共地。请先断电，把 GND 线重新插牢再通电。</p>";
      }
      return;
    }

    if (mcuFault === "swap-pin") {
      if (dsDot) dsDot.style.background = "#F59E0B";
      if (dsGlow) { dsGlow.style.background = "#A855F7"; dsGlow.style.boxShadow = "0 0 18px rgba(168,85,247,0.55)"; }
      if (dsLabel) dsLabel.textContent = "乱闪 / 按键失效";
      if (dsSub) dsSub.textContent = "GPIO18 与 GPIO4 接反 · 电平读取异常";
      if (mcuDiagBox) {
        mcuDiagBox.classList.add("is-err");
        mcuDiagBox.innerHTML = "<strong>故障定位：信号引脚接反</strong><p>按键信号误接到了灯珠数据脚。把 DIN 接回 GPIO18、按键接回 GPIO4 即可恢复。</p>";
      }
      return;
    }

    if (mcuDiagBox) {
      mcuDiagBox.classList.remove("is-err");
      mcuDiagBox.innerHTML = "<strong>电路诊断：回路正常</strong><p>共地完整、引脚对应正确。点击右侧灯牌按键或拖动久坐滑块即可验证逻辑。</p>";
    }

    if (sitAlert) {
      if (dsDot) dsDot.style.background = "#F59E0B";
      if (dsGlow) { dsGlow.style.background = "#F59E0B"; dsGlow.style.boxShadow = "0 0 24px rgba(245,158,11,0.85)"; }
      if (dsLabel) dsLabel.textContent = `久坐 ${mins} 分钟 · 起来活动`;
      if (dsSub) dsSub.textContent = "超过 45 分钟自动切换黄灯呼吸提醒";
    } else {
      if (dsDot) dsDot.style.background = mode.glow;
      if (dsGlow) { dsGlow.style.background = mode.glow; dsGlow.style.boxShadow = mode.id === "off" ? "none" : `0 0 22px ${mode.glow}`; }
      if (dsLabel) dsLabel.textContent = mode.label;
      if (dsSub) dsSub.textContent = `${mode.sub} · 久坐 ${mins} 分钟`;
    }
  }

  document.getElementById("dsCycleBtn")?.addEventListener("click", () => {
    if (mcuFault !== "normal") {
      playTone(160, 0.14, 0.05, "sawtooth");
      window.__cmToast?.("当前处于故障态，请先排查接线");
      return;
    }
    mcuModeIdx = (mcuModeIdx + 1) % MCU_MODES.length;
    playTone(540, 0.06, 0.04);
    renderMcu();
  });
  sitMinutes?.addEventListener("input", renderMcu);
  document.querySelectorAll("[data-mcu-fault]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-mcu-fault]").forEach((b) => b.classList.toggle("is-active", b === btn));
      mcuFault = btn.getAttribute("data-mcu-fault") || "normal";
      renderMcu();
    });
  });
  renderMcu();

  /* ---------------- Tier 3: Desk Agree Button PCB Sim ---------------- */
  let pcbMuted = false;
  let pcbLevel = 2;
  let pressStart = 0;
  let pressHoldTimer = null;
  const pcbAssembly = document.getElementById("pcbAssembly");
  const pcbEnclosure = document.getElementById("pcbEnclosure");
  const mechKeyBtn = document.getElementById("mechKeyBtn");
  const mechCapText = document.getElementById("mechCapText");
  const knobDial = document.getElementById("knobDial");
  const knobValOut = document.getElementById("knobValOut");
  const pcbLog = document.getElementById("pcbLog");

  function logPcb(msg) {
    if (!pcbLog) return;
    const div = document.createElement("div");
    const ts = new Date().toTimeString().slice(0, 8);
    div.textContent = `[${ts}] ${msg}`;
    pcbLog.appendChild(div);
    pcbLog.scrollTop = pcbLog.scrollHeight;
  }

  function renderPcb() {
    if (knobDial) knobDial.style.transform = `rotate(${(pcbLevel - 2) * 38}deg)`;
    if (knobValOut) knobValOut.textContent = `档位 ${pcbLevel} / 4`;
    const dots = document.querySelectorAll("#pcbLedBar .pcb-led i");
    dots.forEach((dot, idx) => {
      if (pcbMuted) {
        dot.style.background = idx === 3 ? "#E85D2A" : "#333842";
        dot.style.boxShadow = idx === 3 ? "0 0 14px rgba(232,93,42,0.85)" : "none";
      } else {
        const active = idx < pcbLevel;
        dot.style.background = active ? "#22C55E" : "#333842";
        dot.style.boxShadow = active ? "0 0 14px rgba(34,197,94,0.8)" : "none";
      }
    });
  }

  function onKeyDown() {
    pressStart = Date.now();
    mechKeyBtn?.classList.add("is-down");
    playTone(1350, 0.03, 0.06, "square");
    clearTimeout(pressHoldTimer);
    pressHoldTimer = setTimeout(() => {
      pcbMuted = false;
      mechKeyBtn?.classList.add("is-approved");
      if (mechCapText) mechCapText.textContent = "已发送：同意";
      playTone(880, 0.14, 0.05);
      logPcb("长按 >0.6s：HID 发送 AI 确认指令（绿灯）");
      renderPcb();
      setTimeout(() => {
        mechKeyBtn?.classList.remove("is-approved");
        if (mechCapText) mechCapText.textContent = pcbMuted ? "已静音" : "同意 / 静音";
      }, 900);
    }, 620);
  }

  function onKeyUp() {
    if (!pressStart) return;
    const held = Date.now() - pressStart;
    pressStart = 0;
    clearTimeout(pressHoldTimer);
    mechKeyBtn?.classList.remove("is-down");
    if (held < 620) {
      pcbMuted = !pcbMuted;
      if (mechCapText) mechCapText.textContent = pcbMuted ? "已静音" : "同意 / 静音";
      logPcb(pcbMuted ? "短按：切换会议静音（L4 橙红灯亮）" : "短按：解除静音（恢复绿灯）");
      renderPcb();
    }
  }

  mechKeyBtn?.addEventListener("pointerdown", onKeyDown);
  mechKeyBtn?.addEventListener("pointerup", onKeyUp);
  mechKeyBtn?.addEventListener("pointerleave", onKeyUp);
  mechKeyBtn?.addEventListener("keydown", (e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); if (!pressStart) onKeyDown(); } });
  mechKeyBtn?.addEventListener("keyup", (e) => { if (e.key === " " || e.key === "Enter") onKeyUp(); });

  document.getElementById("knobDownBtn")?.addEventListener("click", () => {
    pcbLevel = Math.max(1, pcbLevel - 1);
    playTone(420, 0.04, 0.04);
    logPcb(`旋钮左转：档位 → ${pcbLevel}/4`);
    renderPcb();
  });
  document.getElementById("knobUpBtn")?.addEventListener("click", () => {
    pcbLevel = Math.min(4, pcbLevel + 1);
    playTone(620, 0.04, 0.04);
    logPcb(`旋钮右转：档位 → ${pcbLevel}/4`);
    renderPcb();
  });

  document.getElementById("t3CaseBtn")?.addEventListener("click", (e) => {
    const isOpen = pcbEnclosure?.classList.toggle("is-open");
    e.currentTarget.textContent = isOpen ? "合上外壳" : "拆开外壳";
    e.currentTarget.classList.toggle("is-active", !isOpen);
    logPcb(isOpen ? "已拆开 3D 打印外壳，露出 PCB 元件面" : "已合上 3D 打印外壳");
  });

  document.getElementById("t3FlipBtn")?.addEventListener("click", (e) => {
    const flipped = pcbAssembly?.classList.toggle("is-flipped");
    e.currentTarget.textContent = flipped ? "翻回正面" : "翻到背面查丝印";
    e.currentTarget.classList.toggle("is-active", Boolean(flipped));
  });

  document.getElementById("t3ResetBtn")?.addEventListener("click", () => {
    pcbMuted = false;
    pcbLevel = 2;
    pcbEnclosure?.classList.remove("is-open");
    pcbAssembly?.classList.remove("is-flipped");
    if (mechCapText) mechCapText.textContent = "同意 / 静音";
    const cb = document.getElementById("t3CaseBtn");
    const fb = document.getElementById("t3FlipBtn");
    if (cb) { cb.textContent = "拆开外壳"; cb.classList.add("is-active"); }
    if (fb) { fb.textContent = "翻到背面查丝印"; fb.classList.remove("is-active"); }
    if (pcbLog) pcbLog.innerHTML = "";
    logPcb("USB-C 免驱就绪，独立铜皮复核 0 悬浮孤线");
    renderPcb();
  });

  document.querySelectorAll("[data-pcb-ink]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-pcb-ink]").forEach((b) => b.classList.toggle("is-active", b === btn));
      const color = btn.getAttribute("data-pcb-ink") || "#15181C";
      document.documentElement.style.setProperty("--pcb-ink", color);
      logPcb(`预览油墨工艺切换：${btn.textContent}`);
    });
  });

  logPcb("USB-C 免驱就绪，独立铜皮复核 0 悬浮孤线");
  renderPcb();

  /* ---------------- Flagship: Cyber Fish Tank Tabs ---------------- */
  const fwTabs = document.querySelectorAll("[data-fw-tab]");
  const fwPanes = {
    video: document.getElementById("fwPaneVideo"),
    cad: document.getElementById("fwPaneCad"),
    sim: document.getElementById("fwPaneSim"),
  };
  const tankVideo = document.getElementById("tankVideo");
  const toggleMuteBtn = document.getElementById("toggleMuteBtn");
  const muteLabel = document.getElementById("muteLabel");

  function switchFlagship(tab) {
    fwTabs.forEach((b) => {
      const act = b.getAttribute("data-fw-tab") === tab;
      b.classList.toggle("is-active", act);
      b.setAttribute("aria-selected", String(act));
    });
    Object.entries(fwPanes).forEach(([k, el]) => {
      if (el) el.hidden = k !== tab;
    });
    if (tab === "video") {
      tankVideo?.play().catch(() => {});
    } else {
      tankVideo?.pause();
    }
    if (tab === "cad") {
      window.__initRealStlViewer?.().then((api) => {
        if (!api) return;
        api.resize();
        api.playBuildIntro?.("instant");
      });
    }
    if (tab === "sim") {
      window.__initRealSim3d?.().then((api) => api?.resize?.());
    }
  }

  fwTabs.forEach((btn) => btn.addEventListener("click", () => switchFlagship(btn.getAttribute("data-fw-tab") || "video")));
  document.querySelectorAll("[data-fw-jump]").forEach((btn) => {
    btn.addEventListener("click", () => switchFlagship(btn.getAttribute("data-fw-jump") || "cad"));
  });

  toggleMuteBtn?.addEventListener("click", () => {
    if (!tankVideo) return;
    tankVideo.muted = !tankVideo.muted;
    toggleMuteBtn.setAttribute("aria-pressed", String(!tankVideo.muted));
    if (muteLabel) muteLabel.textContent = tankVideo.muted ? "开启声音" : "关闭声音";
    if (tankVideo.paused) tankVideo.play().catch(() => {});
  });
  document.getElementById("replayBtn")?.addEventListener("click", () => {
    if (!tankVideo) return;
    tankVideo.currentTime = 0;
    tankVideo.play().catch(() => {});
  });
})();
