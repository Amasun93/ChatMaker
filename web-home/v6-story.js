(() => {
  /* =====================================================================
   * ChatMaker V6 — Beginner-Friendly Synchronized Process Story Controller
   * Eliminates "spinner jump-cut": as Left Agent types & checks off steps,
   * Right Stage animates the real causal process (Board -> Code -> USB-C
   * Flash -> Video; Wireframe -> Deploy -> Live Web; 3D Layer Assemble ->
   * Explode -> 360° Drag; WASM Compile -> 3D Demo Tilt -> Live Control).
   * ===================================================================== */

  const CHAPTERS = {
    duino: {
      userText: "我想在工位做个桌面赛博鱼缸，敲两下桌面，鱼和海绵宝宝就游过来冒爱心。",
      thinkAsk: "正在核对板卡引脚与驱动差异...",
      askTitle: "先确认 3 个工程细节，保证一次跑通",
      askIntro: "不同开发板引脚和屏幕驱动差异很大，我先跟你对齐：",
      options: ["ESP-Mosaico + 50mm 棱镜", "板载 QMI8658 敲击感应", "7 层像素堆叠鱼群"],
      thinkBuild: "正在生成 C++ 固件并编译烧录...",
      doneTitle: "已生成固件并直刷真机",
      steps: [
        "核对 ESP-Mosaico 引脚与棱镜开窗坐标",
        "编写 AquariumEngine.h 液体水平仪与鱼群 AI",
        "本地编译 0 报错，已通过 COM5 烧录到真机",
      ],
      status: "烧录完成 · 右侧为真机实拍",
      onBeat(beat, els) {
        setStageBeat(els, beat);
        if (beat === "flash") {
          runFlashProgress(els);
        } else if (beat === "result") {
          const vid = document.getElementById("tankVideo");
          if (vid) {
            vid.currentTime = 0;
            vid.play().catch(() => {});
          }
        }
      },
      onReset(els) {
        resetFlashProgress(els);
        const vid = document.getElementById("tankVideo");
        if (vid) vid.pause();
      },
    },
    web: {
      userText: "光有小屏幕不过瘾，再帮我配一个手机和电脑都能实时养鱼的网页后台。",
      thinkAsk: "正在规划网页模块与无线同步...",
      askTitle: "对齐网页玩法与硬件联动方式",
      askIntro: "选好你想做的深度，我直接把前后端页面一起搭好部署：",
      options: ["实时动态像素鱼缸", "20 种图鉴与繁殖演化", "6 位配对码直连真机"],
      thinkBuild: "正在组装页面并上线 HTTPS...",
      doneTitle: "已构建并部署线上网页孪生",
      steps: [
        "搭出实时养鱼台、饱食/健康/亲密度状态",
        "接入 20 种鱼类图鉴、造景商城与夜市捞鱼",
        "打通手机扫码投喂并上线 fish.idealab.chat",
      ],
      status: "已上线 · 右侧网页可真实点击",
      onBeat(beat, els) {
        setStageBeat(els, beat);
        if (beat === "deploy") {
          mountLiveFishIframe();
          runDeployAddress(els);
        } else if (beat === "result") {
          mountLiveFishIframe();
        }
      },
      onReset(els) {
        resetDeployAddress(els);
      },
    },
    cad: {
      userText: "我不会 CAD 也不懂切片，帮我给 ESP-Mosaico 和 50mm 棱镜设计个能打印的底座。",
      thinkAsk: "正在计算卡扣间隙与免支撑工艺...",
      askTitle: "先锁死装配公差与打印工艺",
      askIntro: "为了一次打印成功、不用加支撑，我按以下结构生成参数模型：",
      options: ["0.25mm 卡扣装配间隙", "9.5° 仰角防滑燕尾脚垫", "全件免支撑平放排盘"],
      thinkBuild: "正在生成 4 件真实 STL 并检查干涉...",
      doneTitle: "已输出真实 STL 与打印切片",
      steps: [
        "生成 4 件参数化实体：外壳、压框、底托、撑脚",
        "完成爆炸干涉检查与 40.4mm 棱镜开窗核验",
        "自动排盘导出 A1 切片（约 56 分钟 / 33.7g）",
      ],
      status: "已就绪 · 右侧可鼠标 360° 拖拽",
      onBeat(beat, els) {
        setStageBeat(els, beat);
        window.__initRealStlViewer?.().then((api) => {
          if (!api) return;
          api.resize();
          if (beat === "assemble") api.playBuildIntro("assemble");
          else if (beat === "explode") api.playBuildIntro("explode");
          else if (beat === "result") api.playBuildIntro("instant");
        });
      },
      onReset() {},
    },
    sim: {
      userText: "我手头还没买 ESP-Mosaico，能不能先在网页里体验真实固件和晃动效果？",
      thinkAsk: "正在准备同源 C++ 固件与虚拟传感器...",
      askTitle: "对齐需要模拟的真实传感器物理",
      askIntro: "没有真机也能先跑通真代码，选好我立即在右侧启动 3D 仿真机：",
      options: ["同源 C++ 编译为 WASM", "前后左右双轴重力倾角", "轻敲水波与摇晃切画风"],
      thinkBuild: "正在加载 WASM 固件与 3D 实体机...",
      doneTitle: "已在浏览器启动真实固件 3D 仿真",
      steps: [
        "将 AquariumEngine.h 原样编译为浏览器 WASM",
        "加载真实 4 件 STL 外壳与 50mm 光学棱镜",
        "挂载虚拟 QMI8658，支持前后左右拖拽倾斜",
      ],
      status: "运行中 · 拖动 3D 机身体验倾角",
      onBeat(beat, els) {
        setStageBeat(els, beat);
        if (beat === "compile") {
          window.__initRealSim3d?.();
        } else if (beat === "demo") {
          window.__sim3dPlayIntroDemo?.();
        } else if (beat === "result") {
          window.__initRealSim3d?.().then((api) => api?.resize());
        }
      },
      onReset() {},
    },
  };

  /* --- Helpers for Process Visual Beats --- */
  function setStageBeat(els, beat) {
    if (!els?.stage) return;
    els.stage.setAttribute("data-beat", beat);
    els.stage.classList.toggle("is-revealed", beat === "result");
    if (els.content) els.content.setAttribute("aria-hidden", String(beat !== "result"));
  }

  let flashInterval = null;
  function resetFlashProgress(els) {
    if (flashInterval) {
      clearInterval(flashInterval);
      flashInterval = null;
    }
    const bar = els?.stage?.querySelector("#flashProgressBar");
    const pct = els?.stage?.querySelector("#flashProgressPct");
    const msg = els?.stage?.querySelector("#flashStatusMsg");
    if (bar) bar.style.width = "0%";
    if (pct) pct.textContent = "0%";
    if (msg) msg.textContent = "正在连接串口 COM5...";
  }

  function runFlashProgress(els) {
    resetFlashProgress(els);
    const bar = els?.stage?.querySelector("#flashProgressBar");
    const pct = els?.stage?.querySelector("#flashProgressPct");
    const msg = els?.stage?.querySelector("#flashStatusMsg");
    let v = 0;
    flashInterval = setInterval(() => {
      v = Math.min(100, v + 5);
      if (bar) bar.style.width = `${v}%`;
      if (pct) pct.textContent = `${v}%`;
      if (msg) {
        if (v < 28) msg.textContent = "串口 COM5 已连接 · 擦除 Flash 扇区...";
        else if (v < 88) msg.textContent = "正在写入 CyberAquariumV2.bin...";
        else if (v < 100) msg.textContent = "校验哈希并重启 ESP-Mosaico...";
        else msg.textContent = "烧录成功 ✓ 正在点亮真机画面";
      }
      if (v >= 100) {
        clearInterval(flashInterval);
        flashInterval = null;
      }
    }, 65);
  }

  let urlInterval = null;
  function resetDeployAddress(els) {
    if (urlInterval) {
      clearInterval(urlInterval);
      urlInterval = null;
    }
    const u = els?.stage?.querySelector("#deployUrlTyped");
    const b = els?.stage?.querySelector("#deployLiveBadge");
    if (u) u.textContent = "正在分配域名...";
    if (b) b.classList.remove("is-ready");
  }

  function runDeployAddress(els) {
    resetDeployAddress(els);
    const target = "https://fish.idealab.chat";
    const u = els?.stage?.querySelector("#deployUrlTyped");
    const b = els?.stage?.querySelector("#deployLiveBadge");
    let i = 0;
    urlInterval = setInterval(() => {
      i += 2;
      if (u) u.textContent = target.slice(0, i);
      if (i >= target.length) {
        clearInterval(urlInterval);
        urlInterval = null;
        if (b) b.classList.add("is-ready");
      }
    }, 45);
  }

  /* --- Live Scaled fish.idealab.chat Iframe (Ch02) --- */
  let fishMounted = false;
  function fitLiveFishIframe() {
    const box = document.getElementById("liveFishViewport");
    const iframe = document.getElementById("liveFishIframe");
    if (!box || !iframe) return;
    const vw = 1280, vh = 800;
    const bw = box.clientWidth, bh = box.clientHeight;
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
  const FIRST_BEATS = { duino: "board", web: "wireframe", cad: "assemble", sim: "compile" };

  function getEls(key) {
    const section = document.querySelector(`[data-chapter="${key}"]`);
    if (!section) return null;
    return {
      section,
      stream: section.querySelector(".st-chat-stream"),
      stage: section.querySelector(".studio-stage"),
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
    if (el) el.scrollTop = el.scrollHeight;
  }

  function makeThinkingEl(label) {
    const d = document.createElement("div");
    d.className = "st-msg st-thinking is-in";
    d.innerHTML = `<span class="st-dots"><i></i><i></i><i></i></span><span>${label}</span>`;
    return d;
  }

  function renderInstant(key) {
    const cfg = CHAPTERS[key];
    const st = states[key];
    const els = getEls(key);
    if (!cfg || !st || !els || !els.stream) return;

    clearChapterTimers(st);
    st.started = true;
    st.phase = "revealed";
    if (els.progressFill) els.progressFill.style.width = "100%";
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
    cfg.onBeat?.("result", els);
  }

  function playChapter(key) {
    const cfg = CHAPTERS[key];
    const st = states[key];
    const els = getEls(key);
    if (!cfg || !st || !els || !els.stream) return;

    clearChapterTimers(st);
    cfg.onReset?.(els);
    st.started = true;
    st.phase = "playing";
    els.stream.innerHTML = "";
    if (els.progressFill) els.progressFill.style.width = "8%";

    // Beat 1 starts IMMEDIATELY alongside user typing so Right Stage is never blank!
    cfg.onBeat?.(FIRST_BEATS[key], els);

    const userEl = document.createElement("div");
    userEl.className = "st-msg st-user is-in";
    const textSpan = document.createElement("span");
    const caret = document.createElement("span");
    caret.className = "st-caret";
    userEl.appendChild(textSpan);
    userEl.appendChild(caret);
    els.stream.appendChild(userEl);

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
        if (els.progressFill) els.progressFill.style.width = "24%";

        const think1 = makeThinkingEl(cfg.thinkAsk);
        els.stream.appendChild(think1);
        scrollBottom(els.stream);

        createTimer(st, () => {
          think1.remove();
          if (els.progressFill) els.progressFill.style.width = "38%";

          // Trigger Beat 2 for Ch01 (live C++ code) while clarifying card opens!
          if (key === "duino") cfg.onBeat?.("code", els);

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
              if (els.progressFill) els.progressFill.style.width = `${44 + i * 7}%`;
            }, 300 + i * 380);
          });

          const afterChips = 300 + chips.length * 380 + 240;
          createTimer(st, () => {
            const think2 = makeThinkingEl(cfg.thinkBuild);
            els.stream.appendChild(think2);
            scrollBottom(els.stream);

            // Trigger build/deploy/explode/demo beats right as execution begins!
            if (key === "duino") cfg.onBeat?.("flash", els);
            else if (key === "web") cfg.onBeat?.("deploy", els);
            else if (key === "cad") cfg.onBeat?.("explode", els);
            else if (key === "sim") cfg.onBeat?.("demo", els);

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
                }, 220 + i * 360);
              });

              const finishDelay = 220 + lis.length * 360 + (key === "duino" ? 360 : 280);
              createTimer(st, () => {
                doneEl.querySelector(".st-status-pill")?.classList.add("is-in");
                if (els.progressFill) els.progressFill.style.width = "100%";
                st.phase = "revealed";
                scrollBottom(els.stream);
                cfg.onBeat?.("result", els);
              }, finishDelay);
            }, key === "duino" ? 420 : 540);
          }, afterChips);
        }, 620);
      }
    }, 32);
  }

  // Initialize controls & observers
  const navDots = [...document.querySelectorAll(".site-nav a[data-ch-nav]")];
  Object.keys(CHAPTERS).forEach((key) => {
    states[key] = { phase: "idle", started: false, timers: [], typeInterval: null };
    const els = getEls(key);
    if (!els) return;

    setStageBeat(els, FIRST_BEATS[key]);
    els.replayBtn?.addEventListener("click", () => playChapter(key));
    els.skipBtns.forEach((btn) => btn.addEventListener("click", () => renderInstant(key)));
    if (els.stream) {
      els.stream.innerHTML = `<div class="st-idle-hint">向下滚动到此幕，同步演示 AI 从构想到落地的每一步</div>`;
    }
  });

  if ("IntersectionObserver" in window) {
    const chObs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          const key = entry.target.getAttribute("data-chapter");
          if (!key || !states[key]) return;
          if (entry.isIntersecting) {
            if (!states[key].started) playChapter(key);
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

  // Public deterministic hooks for verification
  window.__v6Story = {
    playChapter,
    skipChapter: renderInstant,
    setBeat: (key, beat) => {
      const els = getEls(key);
      if (!els) return;
      CHAPTERS[key]?.onBeat?.(beat, els);
    },
    skipAll: () => Object.keys(CHAPTERS).forEach((k) => renderInstant(k)),
    getState: () => ({
      chapters: Object.fromEntries(
        Object.entries(states).map(([k, v]) => {
          const els = getEls(k);
          return [k, { phase: v.phase, started: v.started, beat: els?.stage?.getAttribute("data-beat") || null }];
        })
      ),
      fishMounted,
    }),
  };
})();
