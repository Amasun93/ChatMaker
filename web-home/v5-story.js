(() => {
  /* =====================================================================
   * ChatMaker V5 — 4 Dedicated Scrolling Chapters Controller
   * Left Pane: Slow, realistic typing -> thinking -> clarifying ticks ->
   *            execution checkmarks (~5.4s per chapter)
   * Right Pane: Calm standby card until Left finishes, then pops in!
   * Includes live scaled fish.idealab.chat iframe & ESP-Mosaico sim.
   * ===================================================================== */

  const CHAPTERS = {
    duino: {
      userText: "我想在工位做个桌面赛博鱼缸，敲两下桌面，鱼和海绵宝宝就游过来冒爱心。",
      thinkAsk: "正在核对板卡驱动与交互需求...",
      askTitle: "先确认 3 个工程细节，保证一次跑通",
      askIntro: "不同开发板引脚和屏幕驱动差异很大，我先跟你对齐：",
      options: ["ESP-Mosaico + 50mm 棱镜", "板载 QMI8658 敲击感应", "7 层像素堆叠鱼群"],
      thinkBuild: "正在生成固件代码并编译烧录...",
      doneTitle: "已生成固件并直刷真机",
      steps: [
        "核对 ESP-Mosaico 引脚与棱镜开窗坐标",
        "编写防阻塞状态机、液体水平仪与鱼群 AI",
        "本地编译 0 报错，已通过串口下载到真机",
      ],
      status: "已完成 · 右侧真机实拍已弹出",
      standbyTitle: "等待左侧对话确认目标...",
      standbyDesc: "确认硬件方案与交互细节后，这里会弹出烧录后的真机实拍。",
      onReveal() {
        const vid = document.getElementById("tankVideo");
        if (vid) {
          vid.currentTime = 0;
          vid.play().catch(() => {});
        }
      },
      onReset() {
        const vid = document.getElementById("tankVideo");
        if (vid) vid.pause();
      },
    },
    web: {
      userText: "光有小屏幕不过瘾，再帮我配一个手机和电脑都能实时养鱼的网页后台。",
      thinkAsk: "正在设计网页功能与无线同步接口...",
      askTitle: "对齐网页玩法与硬件联动方式",
      askIntro: "选好你想做的深度，我直接把前后端页面一起搭好部署：",
      options: ["实时动态像素鱼缸", "20 种图鉴与繁殖演化", "6 位配对码直连真机"],
      thinkBuild: "正在构建并发布网页孪生站点...",
      doneTitle: "已构建并部署线上网页孪生",
      steps: [
        "搭建实时养鱼台、饱食/健康/亲密度状态",
        "接入 20 种鱼类图鉴、造景商城与夜市捞鱼",
        "打通手机扫码投喂与桌面硬件无线同步接口",
      ],
      status: "已上线 · fish.idealab.chat 实时运行中",
      standbyTitle: "等待左侧对话确认网页方案...",
      standbyDesc: "确认功能范围后，这里会接入真实在线运行的网页孪生。",
      onReveal() {
        mountLiveFishIframe();
      },
    },
    cad: {
      userText: "我不会 CAD 也不懂切片，帮我给 ESP-Mosaico 和 50mm 棱镜设计个能打印的底座。",
      thinkAsk: "正在计算装配间隙与免支撑结构...",
      askTitle: "先锁死装配公差与打印工艺",
      askIntro: "为了一次打印成功、不用加支撑，我按以下结构生成参数模型：",
      options: ["0.25mm 卡扣装配间隙", "9.5° 仰角防滑燕尾脚垫", "全件免支撑平放排盘"],
      thinkBuild: "正在生成 4 件真实 STL 并检查干涉...",
      doneTitle: "已输出真实 STL 与打印切片",
      steps: [
        "生成 4 件参数化实体：外壳、压框、底托、撑脚",
        "完成爆炸干涉检查与 40.4mm 棱镜开窗核验",
        "自动排盘导出 A1 切片（预计 56 分钟 / 33.7g）",
      ],
      status: "已就绪 · 右侧可鼠标拖拽 360° 旋转",
      standbyTitle: "等待左侧对话确认结构参数...",
      standbyDesc: "确认公差与仰角后，这里会加载可 360° 拖拽的真实 3D STL 模型。",
      onReveal() {
        window.__initRealStlViewer?.().then((api) => api?.resize());
      },
    },
    sim: {
      userText: "我手头还没买 ESP-Mosaico，能不能先在网页里体验敲击和晃动的效果？",
      thinkAsk: "正在配置六轴 IMU 物理参数...",
      askTitle: "先对齐需要模拟的传感器物理",
      askIntro: "没有真机也能先跑通手感，选好我立即在右侧启动仿真机：",
      options: ["重力耦合液体水平仪", "轻敲水波与冒爱心", "摇一摇切换画风彩蛋"],
      thinkBuild: "正在浏览器启动硬件物理仿真...",
      doneTitle: "已在浏览器启动物理仿真机",
      steps: [
        "按真机尺寸搭建 ESP-Mosaico + 纯黑棱镜视窗",
        "挂载阻尼晃水弹簧与重力约束鱼群边界",
        "接通拖拽倾斜、点击轻敲与摇晃切画风交互",
      ],
      status: "运行中 · 可直接拖动机身体验",
      standbyTitle: "等待左侧对话确认传感器规则...",
      standbyDesc: "确认模拟参数后，这里会弹出可拖可敲的 ESP-Mosaico 仿真机。",
      onReveal() {
        if (window.__simEngine) window.__simEngine.triggerWelcomeWave();
      },
    },
  };

  /* --- Live Scaled fish.idealab.chat Iframe (Ch02) --- */
  let fishMounted = false;
  function fitLiveFishIframe() {
    const box = document.getElementById("liveFishViewport");
    const iframe = document.getElementById("liveFishIframe");
    if (!box || !iframe) return;
    const vw = 1280;
    const vh = 800;
    const bw = box.clientWidth;
    const bh = box.clientHeight;
    if (bw < 20 || bh < 20) return;
    const scale = Math.min(bw / vw, bh / vh);
    iframe.style.width = `${vw}px`;
    iframe.style.height = `${vh}px`;
    iframe.style.transform = `translate(-50%, -50%) scale(${scale.toFixed(4)})`;
  }

  function mountLiveFishIframe() {
    const box = document.getElementById("liveFishViewport");
    const loading = document.getElementById("liveFishLoading");
    if (!box) return;
    if (!fishMounted) {
      fishMounted = true;
      const iframe = document.createElement("iframe");
      iframe.id = "liveFishIframe";
      iframe.src = "https://fish.idealab.chat/";
      iframe.title = "fish.idealab.chat 实时在线网页孪生";
      iframe.loading = "eager";
      iframe.allow = "clipboard-write; accelerometer; gyroscope";
      iframe.referrerPolicy = "no-referrer-when-downgrade";
      iframe.addEventListener("load", () => {
        if (loading) loading.hidden = true;
        iframe.classList.add("is-loaded");
        fitLiveFishIframe();
      });
      box.appendChild(iframe);
      // Safety hide loading hint after 5.5s in case third-party subresource stalls load event
      setTimeout(() => {
        if (loading) loading.hidden = true;
        iframe.classList.add("is-loaded");
      }, 5500);
      if ("ResizeObserver" in window) {
        new ResizeObserver(fitLiveFishIframe).observe(box);
      } else {
        window.addEventListener("resize", fitLiveFishIframe);
      }
    }
    fitLiveFishIframe();
  }

  /* --- Chapter Playback State Machine --- */
  const states = {};

  function getEls(key) {
    const section = document.querySelector(`[data-chapter="${key}"]`);
    if (!section) return null;
    return {
      section,
      stream: section.querySelector(".st-chat-stream"),
      stage: section.querySelector(".studio-stage"),
      standby: section.querySelector(".stage-standby"),
      content: section.querySelector(".stage-content"),
      replayBtn: section.querySelector(".js-replay-chapter"),
      skipBtns: [...section.querySelectorAll(".js-skip-chapter")],
      progressFill: section.querySelector(".st-progress-fill"),
    };
  }

  function createTimer(st, fn, ms) {
    const id = setTimeout(() => {
      st.timers = st.timers.filter((x) => x !== id);
      fn();
    }, ms);
    st.timers.push(id);
    return id;
  }

  function clearChapterTimers(st) {
    st.timers.forEach((id) => clearTimeout(id));
    st.timers = [];
    if (st.typeInterval) {
      clearInterval(st.typeInterval);
      st.typeInterval = null;
    }
  }

  function scrollBottom(el) {
    if (!el) return;
    el.scrollTop = el.scrollHeight;
  }

  function makeThinkingEl(label) {
    const d = document.createElement("div");
    d.className = "st-msg st-thinking is-in";
    d.innerHTML = `<span class="st-dots"><i></i><i></i><i></i></span><span>${label}</span>`;
    return d;
  }

  function revealStage(key) {
    const st = states[key];
    const els = getEls(key);
    if (!st || !els) return;
    st.phase = "revealed";
    els.stage?.classList.add("is-revealed");
    if (els.standby) els.standby.setAttribute("aria-hidden", "true");
    if (els.content) els.content.setAttribute("aria-hidden", "false");
    if (els.progressFill) els.progressFill.style.width = "100%";
    CHAPTERS[key].onReveal?.();
  }

  function resetStageToStandby(key) {
    const st = states[key];
    const els = getEls(key);
    if (!st || !els) return;
    st.phase = "standby";
    els.stage?.classList.remove("is-revealed");
    if (els.standby) els.standby.setAttribute("aria-hidden", "false");
    if (els.content) els.content.setAttribute("aria-hidden", "true");
    if (els.progressFill) els.progressFill.style.width = "0%";
    CHAPTERS[key].onReset?.();
  }

  function renderInstant(key) {
    const cfg = CHAPTERS[key];
    const st = states[key];
    const els = getEls(key);
    if (!cfg || !st || !els || !els.stream) return;

    clearChapterTimers(st);
    st.started = true;
    els.stream.innerHTML = `
      <div class="st-msg st-user is-in">${cfg.userText}</div>
      <div class="st-msg st-ai is-in">
        <span class="st-role">ChatMaker · ${cfg.askTitle}</span>
        <p>${cfg.askIntro}</p>
        <div class="st-chips">
          ${cfg.options.map((o) => `<span class="st-chip is-checked"><i>✓</i>${o}</span>`).join("")}
        </div>
      </div>
      <div class="st-msg st-ai st-ai-done is-in">
        <span class="st-role">ChatMaker · ${cfg.doneTitle}</span>
        <ul class="st-steps">
          ${cfg.steps.map((s) => `<li class="is-checked"><span class="st-dot">✓</span><span>${s}</span></li>`).join("")}
        </ul>
        <span class="st-status-pill is-in">${cfg.status}</span>
      </div>
    `;
    scrollBottom(els.stream);
    revealStage(key);
  }

  function playChapter(key) {
    const cfg = CHAPTERS[key];
    const st = states[key];
    const els = getEls(key);
    if (!cfg || !st || !els || !els.stream) return;

    clearChapterTimers(st);
    resetStageToStandby(key);
    st.phase = "playing";
    st.started = true;
    els.stream.innerHTML = "";

    // 1. User typing (~1.25s)
    const userEl = document.createElement("div");
    userEl.className = "st-msg st-user is-in";
    const textSpan = document.createElement("span");
    const caret = document.createElement("span");
    caret.className = "st-caret";
    userEl.appendChild(textSpan);
    userEl.appendChild(caret);
    els.stream.appendChild(userEl);
    if (els.progressFill) els.progressFill.style.width = "12%";

    let charIdx = 0;
    const totalChars = cfg.userText.length;
    st.typeInterval = setInterval(() => {
      charIdx += 1;
      textSpan.textContent = cfg.userText.slice(0, charIdx);
      scrollBottom(els.stream);
      if (charIdx >= totalChars) {
        clearInterval(st.typeInterval);
        st.typeInterval = null;
        caret.remove();
        if (els.progressFill) els.progressFill.style.width = "26%";

        // 2. Thinking dots (0.85s)
        const think1 = makeThinkingEl(cfg.thinkAsk);
        els.stream.appendChild(think1);
        scrollBottom(els.stream);

        createTimer(st, () => {
          think1.remove();
          if (els.progressFill) els.progressFill.style.width = "40%";

          // 3. AI clarifying card + sequential chip checkmarks
          const askEl = document.createElement("div");
          askEl.className = "st-msg st-ai";
          askEl.innerHTML = `
            <span class="st-role">ChatMaker · ${cfg.askTitle}</span>
            <p>${cfg.askIntro}</p>
            <div class="st-chips">
              ${cfg.options.map((o) => `<span class="st-chip"><i>·</i>${o}</span>`).join("")}
            </div>
          `;
          els.stream.appendChild(askEl);
          requestAnimationFrame(() => askEl.classList.add("is-in"));
          scrollBottom(els.stream);

          const chips = [...askEl.querySelectorAll(".st-chip")];
          chips.forEach((chip, i) => {
            createTimer(st, () => {
              chip.classList.add("is-checked");
              const icon = chip.querySelector("i");
              if (icon) icon.textContent = "✓";
              if (els.progressFill) els.progressFill.style.width = `${46 + i * 7}%`;
            }, 340 + i * 440);
          });

          // 4. Brief build indicator (0.55s)
          const afterChips = 340 + chips.length * 440 + 260;
          createTimer(st, () => {
            const think2 = makeThinkingEl(cfg.thinkBuild);
            els.stream.appendChild(think2);
            scrollBottom(els.stream);

            createTimer(st, () => {
              think2.remove();
              const doneEl = document.createElement("div");
              doneEl.className = "st-msg st-ai st-ai-done";
              doneEl.innerHTML = `
                <span class="st-role">ChatMaker · ${cfg.doneTitle}</span>
                <ul class="st-steps">
                  ${cfg.steps.map((s) => `<li><span class="st-dot">·</span><span>${s}</span></li>`).join("")}
                </ul>
                <span class="st-status-pill">${cfg.status}</span>
              `;
              els.stream.appendChild(doneEl);
              requestAnimationFrame(() => doneEl.classList.add("is-in"));
              scrollBottom(els.stream);

              const lis = [...doneEl.querySelectorAll(".st-steps li")];
              lis.forEach((li, i) => {
                createTimer(st, () => {
                  li.classList.add("is-checked");
                  const dot = li.querySelector(".st-dot");
                  if (dot) dot.textContent = "✓";
                  if (els.progressFill) els.progressFill.style.width = `${72 + i * 9}%`;
                  scrollBottom(els.stream);
                }, 260 + i * 430);
              });

              // 5. Final status pill + pop in the right real artifact!
              const finishDelay = 260 + lis.length * 430 + 240;
              createTimer(st, () => {
                doneEl.querySelector(".st-status-pill")?.classList.add("is-in");
                scrollBottom(els.stream);
                revealStage(key);
              }, finishDelay);
            }, 620);
          }, afterChips);
        }, 860);
      }
    }, 36);
  }

  // Initialize chapter controls & observers
  const navDots = [...document.querySelectorAll(".site-nav a[data-ch-nav]")];
  Object.keys(CHAPTERS).forEach((key) => {
    states[key] = { phase: "standby", started: false, timers: [], typeInterval: null };
    const els = getEls(key);
    if (!els) return;

    // Seed standby UI state
    resetStageToStandby(key);

    els.replayBtn?.addEventListener("click", () => playChapter(key));
    els.skipBtns.forEach((btn) => btn.addEventListener("click", () => renderInstant(key)));

    // Gentle placeholder message in chat before scroll arrives
    if (els.stream) {
      els.stream.innerHTML = `<div class="st-idle-hint">向下滚动到此章，自动演示 AI 对话全过程</div>`;
    }
  });

  if ("IntersectionObserver" in window) {
    const chObs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const key = entry.target.getAttribute("data-chapter");
          if (!key || !states[key]) return;
          if (entry.isIntersecting) {
            if (!states[key].started) {
              playChapter(key);
            }
            navDots.forEach((a) => {
              a.classList.toggle("is-current", a.getAttribute("data-ch-nav") === key);
            });
          }
        });
      },
      { threshold: 0.35 }
    );
    Object.keys(CHAPTERS).forEach((key) => {
      const sec = document.querySelector(`[data-chapter="${key}"]`);
      if (sec) chObs.observe(sec);
    });
  } else {
    Object.keys(CHAPTERS).forEach((key) => renderInstant(key));
  }

  /* --- Ch04: ESP-Mosaico Gravity-Coupled Physics Simulator --- */
  function initSim() {
    const simCanvas = document.getElementById("simCanvas");
    const simDevice = document.getElementById("simDevice");
    const simTiltSlider = document.getElementById("simTiltSlider");
    const simRollOut = document.getElementById("simRollOut");
    const simStyleOut = document.getElementById("simStyleOut");
    const simKnockBtn = document.getElementById("simKnockBtn");
    const simShakeBtn = document.getElementById("simShakeBtn");
    const simFeedBtn = document.getElementById("simFeedBtn");
    const simZeroBtn = document.getElementById("simZeroBtn");
    if (!simCanvas) return;

    const ctx = simCanvas.getContext("2d");
    const W = simCanvas.width;
    const H = simCanvas.height;

    let targetTilt = 0, tiltDeg = 0, tiltVel = 0;
    let slosh = 0, sloshVel = 0, waveAmp = 2.6;
    let shake = 0, shakeT = 0, dizzy = 0;
    let styleMode = "stack";
    let t = 0, lastTs = performance.now();
    let isVisible = true;
    let rafId = null;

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
      shake = 1; shakeT = 0; dizzy = 1.9; waveAmp = 18;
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

    let dragging = false, moved = false, sx = 0, st = 0;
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
      rafId = null;
      if (!isVisible) return;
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

      ctx.fillStyle = "#3E9B60";
      [30, 42, W - 44, W - 30].forEach((sx, i) => {
        for (let s = 0; s < 5; s++) ctx.fillRect(sx + Math.sin(t * 2 + s * 0.5 + i) * 3, H - 22 - s * 10, 6, 9);
      });
      ctx.fillStyle = "#E88B2E"; ctx.fillRect(72, H - 46, 20, 28);
      ctx.fillStyle = "#48A860"; ctx.fillRect(75, H - 55, 14, 9);
      ctx.fillStyle = "#F7DC4F"; ctx.fillRect(118, H - 36, 18, 18);
      ctx.fillStyle = "#2E271E"; ctx.fillRect(0, H - 16, W, 16);

      pellets.forEach((p) => {
        if (!p.alive) return;
        p.x -= Math.sin(rad) * p.vy * dt;
        p.y += Math.cos(rad) * p.vy * dt;
        if (p.y > H - 20) { p.y = H - 20; p.vy = 0; }
        ctx.fillStyle = "#F6C244"; ctx.fillRect(p.x - 2.5, p.y - 2.5, 5, 5);
      });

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

      rafId = requestAnimationFrame(tick);
    }

    function ensureLoop() {
      if (rafId == null && isVisible) {
        lastTs = performance.now();
        rafId = requestAnimationFrame(tick);
      }
    }

    const chSim = document.getElementById("ch-sim");
    if (chSim && "IntersectionObserver" in window) {
      new IntersectionObserver(
        (entries) => {
          isVisible = entries[0]?.isIntersecting ?? true;
          if (isVisible) ensureLoop();
        },
        { threshold: 0.05 }
      ).observe(chSim);
    }
    ensureLoop();

    window.__simEngine = {
      triggerWelcomeWave: () => {
        waveAmp = 10;
        spawn("heart", 3, W * 0.5, H * 0.52);
      },
    };
  }

  initSim();

  // Public deterministic hooks for verification
  window.__v5Story = {
    playChapter,
    skipChapter: renderInstant,
    skipAll: () => Object.keys(CHAPTERS).forEach((k) => renderInstant(k)),
    getState: () => ({
      chapters: Object.fromEntries(
        Object.entries(states).map(([k, v]) => [k, { phase: v.phase, started: v.started }])
      ),
      fishMounted,
    }),
  };
})();
