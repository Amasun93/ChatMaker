(() => {
  /* =================================================================
   * V4 ChatMaker Split-View Agent Studio Controller
   * Left pane: animated clarifying Agent conversation
   * Right pane: real artifact output (video / web twin / real STL / sim)
   * ================================================================= */

  const TABS = [
    {
      id: "duino",
      badge: "ChatDuino · 硬件编程",
      inputHint: "继续对 ChatMaker 说：“把敲击灵敏度调高一点...”",
      messages: [
        { role: "user", text: "我想在工位做一个桌面赛博鱼缸，敲两下桌面，鱼和海绵宝宝就游过来冒爱心。" },
        {
          role: "ai-ask",
          title: "先确认 3 个工程细节，保证一次跑通",
          intro: "不同开发板引脚和屏幕驱动差异很大，我先跟你对齐：",
          options: ["ESP-Mosaico + 50mm 棱镜", "板载 QMI8658 敲击感应", "7 层像素堆叠鱼群"],
        },
        {
          role: "ai-done",
          title: "已生成固件并直刷真机",
          steps: [
            "核对 ESP-Mosaico 引脚与棱镜开窗坐标",
            "编写防阻塞状态机、液体水平仪与鱼群 AI",
            "本地编译 0 报错，已通过串口下载到真机",
          ],
          status: "已完成 · 右侧为真机实拍",
        },
      ],
    },
    {
      id: "web",
      badge: "ChatWeb · 网页孪生",
      inputHint: "继续对 ChatMaker 说：“给鱼缸加个繁殖图鉴页...”",
      messages: [
        { role: "user", text: "光有小屏幕不过瘾，再帮我配一个手机和电脑都能养鱼的网页端后台。" },
        {
          role: "ai-ask",
          title: "对齐网页玩法与硬件联动方式",
          intro: "你想把网页做成哪种深度？选好我直接把前后端一起搭好：",
          options: ["拓麻歌子完整养成", "20 种图鉴与繁殖演化", "6 位配对码直连真机"],
        },
        {
          role: "ai-done",
          title: "已构建并部署线上网页孪生",
          steps: [
            "搭建实时养鱼台、饱食/健康/挚友亲密度状态",
            "接入 20 种鱼类图鉴、造景商城与夜市捞鱼",
            "打通手机扫码投喂与桌面硬件无线同步接口",
          ],
          status: "已上线 · fish.idealab.chat",
        },
      ],
    },
    {
      id: "cad",
      badge: "ChatCAD · 3D 建模打印",
      inputHint: "继续对 ChatMaker 说：“帮我把底座改成 9.5° 仰角...”",
      messages: [
        { role: "user", text: "我不会 CAD 也不懂切片，帮我给 ESP-Mosaico 和 50mm 棱镜设计个能打印的底座。" },
        {
          role: "ai-ask",
          title: "先锁死装配公差与打印工艺",
          intro: "为了一次打印成功、不用加支撑，我按以下结构生成参数模型：",
          options: ["0.25mm 卡扣装配间隙", "9.5° 仰角防滑燕尾脚垫", "全件免支撑平放排盘"],
        },
        {
          role: "ai-done",
          title: "已输出真实 STL 与打印切片",
          steps: [
            "生成 4 件参数化实体：外壳、压框、底托、撑脚",
            "完成爆炸干涉检查与 40.4mm 棱镜开窗核验",
            "自动排盘导出 A1 切片文件（预计 56 分钟 / 33.7g）",
          ],
          status: "已就绪 · 右侧为真实 STL 渲染",
        },
      ],
    },
    {
      id: "sim",
      badge: "ChatSim · 无板仿真",
      inputHint: "继续对 ChatMaker 说：“加个摇晃切换画风彩蛋...”",
      messages: [
        { role: "user", text: "我手头还没买 ESP-Mosaico，能不能先在网页里看看敲击和晃动的效果？" },
        {
          role: "ai-ask",
          title: "先对齐需要模拟的传感器物理",
          intro: "我可以在浏览器里还原真机手感和传感器响应：",
          options: ["重力耦合液体水平仪", "轻敲水波与冒爱心", "摇一摇切换画风彩蛋"],
        },
        {
          role: "ai-done",
          title: "已在浏览器启动物理仿真机",
          steps: [
            "按真机尺寸搭建 ESP-Mosaico + 纯黑棱镜视窗",
            "挂载阻尼晃水弹簧与重力约束鱼群边界",
            "接通拖拽倾斜、点击轻敲与摇晃切画风交互",
          ],
          status: "运行中 · 可直接拖动机身体验",
        },
      ],
    },
  ];

  const tabBtns = [...document.querySelectorAll("[data-studio-tab]")];
  const stagePanels = [...document.querySelectorAll("[data-studio-panel]")];
  const chatStream = document.getElementById("studioChatStream");
  const chatBadge = document.getElementById("studioChatBadge");
  const chatInputHint = document.getElementById("studioInputHint");
  const replayChatBtn = document.getElementById("replayChatBtn");

  let activeIdx = 0;
  let animTimers = [];

  function clearAnimTimers() {
    animTimers.forEach((id) => clearTimeout(id));
    animTimers = [];
  }

  function renderChat(tabIdx, instant = false) {
    clearAnimTimers();
    const spec = TABS[tabIdx] || TABS[0];
    if (chatBadge) chatBadge.textContent = spec.badge;
    if (chatInputHint) chatInputHint.textContent = spec.inputHint;
    if (!chatStream) return;

    chatStream.innerHTML = "";
    const created = spec.messages.map((m) => {
      const el = document.createElement("div");
      if (m.role === "user") {
        el.className = "st-msg st-user";
        el.textContent = m.text;
      } else if (m.role === "ai-ask") {
        el.className = "st-msg st-ai";
        el.innerHTML = `
          <span class="st-role">ChatMaker · ${m.title}</span>
          <p>${m.intro}</p>
          <div class="st-chips">
            ${m.options.map((o) => `<span class="st-chip">✓ ${o}</span>`).join("")}
          </div>
        `;
      } else {
        el.className = "st-msg st-ai st-ai-done";
        el.innerHTML = `
          <span class="st-role">ChatMaker · ${m.title}</span>
          <ul class="st-steps">
            ${m.steps.map((s) => `<li><span class="st-dot">✓</span><span>${s}</span></li>`).join("")}
          </ul>
          <span class="st-status-pill">${m.status}</span>
        `;
      }
      chatStream.appendChild(el);
      return el;
    });

    if (instant) {
      created.forEach((el) => el.classList.add("is-in"));
    } else {
      created.forEach((el, i) => {
        const delay = i === 0 ? 40 : i === 1 ? 320 : 680;
        animTimers.push(
          setTimeout(() => {
            el.classList.add("is-in");
            chatStream.scrollTop = chatStream.scrollHeight;
          }, delay)
        );
      });
    }
  }

  function setStudioTab(idx, instant = false) {
    activeIdx = Math.max(0, Math.min(TABS.length - 1, idx));
    tabBtns.forEach((btn, i) => {
      const on = i === activeIdx;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-selected", String(on));
    });
    stagePanels.forEach((p, i) => {
      p.hidden = i !== activeIdx;
    });
    renderChat(activeIdx, instant);

    // Pause video when leaving ChatDuino tab
    const vid = document.getElementById("tankVideo");
    if (vid) {
      if (activeIdx === 0) vid.play().catch(() => {});
      else vid.pause();
    }
  }

  tabBtns.forEach((btn, i) => {
    btn.addEventListener("click", () => setStudioTab(i, false));
  });
  replayChatBtn?.addEventListener("click", () => renderChat(activeIdx, false));

  /* --- Tab 1: Real Web Twin sub-tabs --- */
  const webSubBtns = [...document.querySelectorAll("[data-web-sub]")];
  const webSubImg = document.getElementById("webSubImg");
  const webSubUrl = document.getElementById("webSubUrl");
  const WEB_SUBS = {
    main: { src: "assets/web-twin-main.jpg", url: "fish.idealab.chat · 实时养鱼台" },
    dex: { src: "assets/web-twin-dex.jpg", url: "fish.idealab.chat · 20 种图鉴" },
    shop: { src: "assets/web-twin-shop.jpg", url: "fish.idealab.chat · 造景与配对" },
  };
  webSubBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-web-sub");
      const info = WEB_SUBS[key];
      if (!info) return;
      webSubBtns.forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      if (webSubImg) webSubImg.src = info.src;
      if (webSubUrl) webSubUrl.textContent = info.url;
    });
  });

  /* --- Tab 2: REAL Mosaico STL Scrubber + Print Plate + Real Finish --- */
  const cadSubBtns = [...document.querySelectorAll("[data-cad-sub]")];
  const cadSubPanels = [...document.querySelectorAll("[data-cad-subpanel]")];
  const stlImg = document.getElementById("stlFrameImg");
  const stlSlider = document.getElementById("stlSlider");
  const stlPct = document.getElementById("stlPct");
  const stlPlayBtn = document.getElementById("stlPlayBtn");

  // Preload all 11 real STL studio frames for zero-flicker scrubbing
  const STL_FRAMES = [];
  for (let i = 0; i <= 10; i++) {
    const src = `assets/cad_frames/stl_${String(i).padStart(2, "0")}.jpg`;
    STL_FRAMES.push(src);
    const pre = new Image();
    pre.src = src;
  }

  let stlAnimTimer = null;
  let stlDir = -1;
  let stlFrameIdx = 10;

  function setStlFrame(idx) {
    stlFrameIdx = Math.max(0, Math.min(10, Math.round(idx)));
    if (stlImg) stlImg.src = STL_FRAMES[stlFrameIdx];
    if (stlSlider) stlSlider.value = String(stlFrameIdx);
    if (stlPct) stlPct.textContent = `${stlFrameIdx * 10}%`;
  }

  function stopStlPlay() {
    if (stlAnimTimer) {
      clearInterval(stlAnimTimer);
      stlAnimTimer = null;
      if (stlPlayBtn) stlPlayBtn.textContent = "播放动画";
    }
  }

  stlSlider?.addEventListener("input", () => {
    stopStlPlay();
    setStlFrame(Number(stlSlider.value));
  });

  stlPlayBtn?.addEventListener("click", () => {
    if (stlAnimTimer) {
      stopStlPlay();
      return;
    }
    if (stlPlayBtn) stlPlayBtn.textContent = "暂停";
    stlAnimTimer = setInterval(() => {
      let next = stlFrameIdx + stlDir;
      if (next <= 0) { next = 0; stlDir = 1; }
      else if (next >= 10) { next = 10; stlDir = -1; }
      setStlFrame(next);
    }, 110);
  });

  cadSubBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-cad-sub");
      cadSubBtns.forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      cadSubPanels.forEach((p) => {
        p.hidden = p.getAttribute("data-cad-subpanel") !== key;
      });
      if (key !== "explode") stopStlPlay();
    });
  });

  setStlFrame(10);

  /* --- Tab 3: Compact ESP-Mosaico Gravity-Tilt Simulator --- */
  const simCanvas = document.getElementById("simCanvas");
  const simDevice = document.getElementById("simDevice");
  const simTiltSlider = document.getElementById("simTiltSlider");
  const simRollOut = document.getElementById("simRollOut");
  const simStyleOut = document.getElementById("simStyleOut");
  const simKnockBtn = document.getElementById("simKnockBtn");
  const simShakeBtn = document.getElementById("simShakeBtn");
  const simFeedBtn = document.getElementById("simFeedBtn");
  const simZeroBtn = document.getElementById("simZeroBtn");

  function initSim() {
    if (!simCanvas) return;
    const ctx = simCanvas.getContext("2d");
    const W = simCanvas.width;
    const H = simCanvas.height;

    let targetTilt = 0;
    let tiltDeg = 0;
    let tiltVel = 0;
    let slosh = 0;
    let sloshVel = 0;
    let waveAmp = 2.6;
    let shake = 0;
    let shakeT = 0;
    let dizzy = 0;
    let styleMode = "stack";
    let t = 0;
    let lastTs = performance.now();

    const fish = [
      { x: 0.24, y: 0.56, vx: 0.16, dir: 1, kind: "clown", s: 0.96, ph: 0.2 },
      { x: 0.72, y: 0.45, vx: -0.14, dir: -1, kind: "tang", s: 0.9, ph: 1.5 },
      { x: 0.5, y: 0.68, vx: 0.12, dir: 1, kind: "neon", s: 0.85, ph: 2.9 },
    ];
    const pellets = [];
    const parts = [];

    function spawn(type, n, ox = W * 0.5, oy = H * 0.46) {
      for (let i = 0; i < n; i++) {
        parts.push({
          type,
          x: ox + (Math.random() - 0.5) * 110,
          y: oy + (Math.random() - 0.5) * 40,
          vx: (Math.random() - 0.5) * (type === "spark" ? 120 : 28),
          vy: type === "drop" ? -42 - Math.random() * 44 : -26 - Math.random() * 24,
          life: 1,
          col: ["#38BDF8", "#F472B6", "#FBBF24", "#34D399"][i % 4],
          ph: Math.random() * 6,
        });
      }
    }

    function setTilt(deg) {
      targetTilt = Math.max(-32, Math.min(32, deg));
      if (simTiltSlider) simTiltSlider.value = String(Math.round(targetTilt));
      if (simRollOut) simRollOut.textContent = `${targetTilt > 0 ? "+" : ""}${Math.round(targetTilt)}°`;
    }

    function knock() {
      waveAmp = Math.min(15, waveAmp + 8);
      sloshVel += (Math.random() > 0.5 ? 1 : -1) * 1.4;
      spawn("heart", 4, W * 0.5, H * 0.56);
      spawn("drop", 6, W * 0.5, H * 0.3);
    }

    function shakeEgg() {
      shake = 1;
      shakeT = 0;
      dizzy = 1.9;
      waveAmp = 18;
      sloshVel += (Math.random() > 0.5 ? 1 : -1) * 3.1;
      styleMode = styleMode === "stack" ? "ascii" : "stack";
      if (simStyleOut) simStyleOut.textContent = styleMode === "stack" ? "3D 像素" : "字符鱼";
      spawn("spark", 14, W * 0.5, H * 0.48);
    }

    function feed() {
      for (let i = 0; i < 5; i++) {
        pellets.push({ x: W * (0.24 + i * 0.13), y: H * 0.24, vy: 20 + Math.random() * 12, alive: true });
      }
      spawn("heart", 2);
    }

    simTiltSlider?.addEventListener("input", () => {
      const next = Number(simTiltSlider.value);
      sloshVel += (next - targetTilt) * 0.04;
      waveAmp = Math.min(12, waveAmp + Math.abs(next - targetTilt) * 0.14);
      setTilt(next);
    });
    simKnockBtn?.addEventListener("click", knock);
    simShakeBtn?.addEventListener("click", shakeEgg);
    simFeedBtn?.addEventListener("click", feed);
    simZeroBtn?.addEventListener("click", () => setTilt(0));

    let dragging = false;
    let moved = false;
    let sx = 0;
    let st = 0;
    simDevice?.addEventListener("pointerdown", (e) => {
      dragging = true; moved = false; sx = e.clientX; st = targetTilt;
      simDevice.setPointerCapture?.(e.pointerId);
    });
    simDevice?.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const dx = e.clientX - sx;
      if (Math.abs(dx) > 5) moved = true;
      if (moved) setTilt(st + dx * 0.28);
    });
    simDevice?.addEventListener("pointerup", () => {
      if (!dragging) return;
      dragging = false;
      if (!moved) knock();
    });
    simDevice?.addEventListener("pointercancel", () => { dragging = false; });

    function drawFish(x, y, dir, kind, s, wob) {
      ctx.save(); ctx.translate(x, y); ctx.scale(dir * s, s);
      const pal = {
        clown: ["#FF7326", "#FFFFFF", "#FF9A52"],
        tang: ["#2176FF", "#FFE14D", "#1242A8"],
        neon: ["#00D2FF", "#FF4081", "#0C4A6E"],
      }[kind] || ["#FF7326", "#FFFFFF", "#FF9A52"];
      const wag = Math.sin(wob) * 2.5;
      ctx.fillStyle = pal[2]; ctx.fillRect(-20, -6 + wag, 7, 12);
      ctx.fillStyle = pal[0]; ctx.fillRect(-13, -7, 26, 14); ctx.fillRect(-9, -9, 18, 18);
      ctx.fillStyle = pal[1]; ctx.fillRect(-3, -8, 5, 16);
      ctx.fillStyle = "#FFF"; ctx.fillRect(6, -4, 4, 4);
      ctx.fillStyle = "#000"; ctx.fillRect(8, -3, 2, 2);
      ctx.restore();
    }

    function drawHeart(x, y, sz, alpha) {
      ctx.globalAlpha = Math.max(0, alpha);
      ctx.fillStyle = "#F472B6";
      ctx.fillRect(x - sz, y - sz, sz, sz);
      ctx.fillRect(x + sz * 0.2, y - sz, sz, sz);
      ctx.fillRect(x - sz * 1.4, y - sz * 0.15, sz * 2.8, sz);
      ctx.fillRect(x - sz * 0.9, y + sz * 0.85, sz * 1.8, sz * 0.8);
      ctx.globalAlpha = 1;
    }

    function tick(now) {
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;
      t += dt;

      tiltVel = (tiltVel + (targetTilt - tiltDeg) * 40 * dt) * Math.exp(-7 * dt);
      tiltDeg += tiltVel * dt;
      sloshVel = (sloshVel - slosh * 24 * dt) * Math.exp(-3.4 * dt);
      slosh += sloshVel * dt;
      waveAmp = 2.6 + (waveAmp - 2.6) * Math.exp(-2 * dt);
      if (dizzy > 0) dizzy = Math.max(0, dizzy - dt);

      let jx = 0, jr = 0;
      if (shake > 0.01) {
        shakeT += dt * 42;
        jx = Math.sin(shakeT) * 11 * shake;
        jr = Math.cos(shakeT * 0.85) * 5 * shake;
        shake *= Math.exp(-3.8 * dt);
      }
      if (simDevice) {
        simDevice.style.transform = `translateX(${jx.toFixed(1)}px) rotate(${(tiltDeg + jr).toFixed(2)}deg)`;
      }

      ctx.fillStyle = "#000";
      ctx.fillRect(0, 0, W, H);
      const rad = ((-tiltDeg * Math.PI) / 180) + slosh * 0.22;
      const baseY = H * 0.28;
      const surfY = (x) => baseY + Math.tan(rad) * (x - W * 0.5) + Math.sin(x * 0.036 + t * 3.1) * waveAmp;

      ctx.save();
      ctx.beginPath();
      for (let x = -16; x <= W + 16; x += 10) {
        const y = surfY(x);
        if (x === -16) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.lineTo(W + 30, H + 30); ctx.lineTo(-30, H + 30); ctx.closePath();
      const wg = ctx.createLinearGradient(0, baseY, 0, H);
      wg.addColorStop(0, "rgba(20, 62, 88, 0.36)");
      wg.addColorStop(0.45, "rgba(0,0,0,0)");
      ctx.fillStyle = wg; ctx.fill();
      ctx.clip();

      // Decor
      ctx.fillStyle = "#3E9B60";
      [30, 42, W - 44, W - 30].forEach((sx, i) => {
        for (let s = 0; s < 5; s++) ctx.fillRect(sx + Math.sin(t * 2 + s * 0.5 + i) * 3, H - 22 - s * 10, 6, 9);
      });
      ctx.fillStyle = "#E88B2E"; ctx.fillRect(72, H - 46, 20, 28);
      ctx.fillStyle = "#48A860"; ctx.fillRect(75, H - 55, 14, 9);
      ctx.fillStyle = "#F7DC4F"; ctx.fillRect(118, H - 36, 18, 18);
      ctx.fillStyle = "#2E271E"; ctx.fillRect(0, H - 16, W, 16);

      // Pellets
      pellets.forEach((p) => {
        if (!p.alive) return;
        p.x -= Math.sin(rad) * p.vy * dt;
        p.y += Math.cos(rad) * p.vy * dt;
        if (p.y > H - 20) { p.y = H - 20; p.vy = 0; }
        ctx.fillStyle = "#F6C244"; ctx.fillRect(p.x - 2.5, p.y - 2.5, 5, 5);
      });

      // Fish
      fish.forEach((f) => {
        f.x += (f.vx + slosh * 0.22) * dt;
        if (f.x > 0.86) { f.x = 0.86; f.vx = -Math.abs(f.vx); f.dir = -1; }
        else if (f.x < 0.14) { f.x = 0.14; f.vx = Math.abs(f.vx); f.dir = 1; }
        const fx = f.x * W;
        const fy = Math.max(surfY(fx) + 22, Math.min(H - 32, f.y * H + Math.sin(t * 2.6 + f.ph) * 6));
        for (const p of pellets) {
          if (p.alive && Math.hypot(p.x - fx, p.y - fy) < 22) {
            p.alive = false; spawn("heart", 1, fx, fy - 14);
          }
        }
        if (styleMode === "stack") {
          drawFish(fx, fy, f.dir, f.kind, f.s, t * 7 + f.ph);
        } else {
          ctx.save(); ctx.translate(fx, fy); ctx.scale(f.dir, 1);
          ctx.font = "700 14px ui-monospace, monospace";
          ctx.textAlign = "center"; ctx.textBaseline = "middle";
          ctx.fillStyle = f.kind === "clown" ? "#FF9F43" : f.kind === "tang" ? "#54A0FF" : "#00D2D3";
          ctx.fillText(dizzy > 0 ? "><(x>" : "><((o>", 0, 0);
          ctx.restore();
        }
      });
      for (let i = pellets.length - 1; i >= 0; i--) if (!pellets[i].alive) pellets.splice(i, 1);
      ctx.restore();

      // Surface line
      ctx.strokeStyle = "#5CE1FF"; ctx.lineWidth = 2.5;
      ctx.beginPath();
      for (let x = 0; x <= W; x += 8) {
        const y = surfY(x);
        if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      for (let i = parts.length - 1; i >= 0; i--) {
        const p = parts[i];
        p.x += p.vx * dt; p.y += p.vy * dt;
        if (p.type === "drop") p.vy += 150 * dt;
        p.life -= dt * (p.type === "spark" ? 1.3 : 0.7);
        if (p.life <= 0) { parts.splice(i, 1); continue; }
        if (p.type === "heart") drawHeart(p.x + Math.sin(t * 4 + p.ph) * 3, p.y, 3.6, p.life);
        else {
          ctx.globalAlpha = Math.max(0, p.life);
          ctx.fillStyle = p.type === "drop" ? "#7DD3FC" : p.col;
          ctx.fillRect(p.x - 2, p.y - 2, 4, 4);
          ctx.globalAlpha = 1;
        }
      }

      requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
  }

  initSim();
  // Start on Tab 0 showing messages immediately settled (instant = true) so first impression is full & sharp
  setStudioTab(0, true);
})();
