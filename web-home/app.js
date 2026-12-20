(() => {
  const MIRRORS = {
    gitee: {
      url: "https://gitee.com/amasun93/ChatMaker",
      label: "国内镜像 · Gitee",
    },
    github: {
      url: "https://github.com/Amasun93/ChatMaker",
      label: "GitHub",
    },
  };

  function buildPrompt(mirrorKey) {
    const repoUrl = (MIRRORS[mirrorKey] || MIRRORS.gitee).url;
    return [
      "请从这个仓库安装 ChatMaker Skill：",
      repoUrl,
      "",
      "安装要求：",
      "1. 只安装 ChatMaker Skill 及其内部模块，不要扫描我电脑里的其他 AI 应用，也不要擅自安装额外 MCP 或后台服务。",
      "2. 安装完成后统一使用 $chatmaker 作为唯一入口，先启用纯生成能力；只有在我需要真机编译、烧录或本地渲染时，再提示我准备本地环境。",
      "3. 装好后请立刻带我做一个「1 分钟免硬件初体验」：直接生成一个可在浏览器打开的精致互动小作品（例如带像素表情的桌面番茄钟，或可实时调参数的 3D 创意小物件预览），让我马上看到效果！",
    ].join("\n");
  }

  let currentMirror = "gitee";
  let copyTimer = null;
  let toastTimer = null;

  const header = document.getElementById("siteHeader");
  const promptText = document.getElementById("promptText");
  const repoInlineLink = document.getElementById("repoInlineLink");
  const copyMainBtn = document.getElementById("copyMainBtn");
  const copyMainLabel = document.getElementById("copyMainLabel");
  const mirrorSwitch = document.getElementById("mirrorSwitch");
  const panelAgent = document.getElementById("panelAgent");
  const panelWeb = document.getElementById("panelWeb");
  const tabAgent = document.getElementById("tabAgent");
  const tabWeb = document.getElementById("tabWeb");
  const switchToAgentBtn = document.getElementById("switchToAgentBtn");
  const tankVideo = document.getElementById("tankVideo");
  const toggleMuteBtn = document.getElementById("toggleMuteBtn");
  const muteLabel = document.getElementById("muteLabel");
  const replayBtn = document.getElementById("replayBtn");
  const toastEl = document.getElementById("toast");

  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.hidden = false;
    requestAnimationFrame(() => toastEl.classList.add("is-open"));
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.classList.remove("is-open");
      setTimeout(() => {
        if (!toastEl.classList.contains("is-open")) toastEl.hidden = true;
      }, 240);
    }, 2200);
  }

  async function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (_) {
        // Fallback below for restricted webviews (e.g. WeChat)
      }
    }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-9999px";
    ta.style.left = "-9999px";
    ta.style.fontSize = "16px";
    document.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, text.length);
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_) {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  function renderPrompt() {
    const info = MIRRORS[currentMirror] || MIRRORS.gitee;
    if (promptText) promptText.textContent = buildPrompt(currentMirror);
    if (repoInlineLink) repoInlineLink.href = info.url;
  }

  function setMode(mode) {
    const isAgent = mode === "agent";
    tabAgent.classList.toggle("is-active", isAgent);
    tabAgent.setAttribute("aria-selected", String(isAgent));
    tabWeb.classList.toggle("is-active", !isAgent);
    tabWeb.setAttribute("aria-selected", String(!isAgent));
    panelAgent.hidden = !isAgent;
    panelWeb.hidden = isAgent;
    mirrorSwitch.style.display = isAgent ? "inline-flex" : "none";
  }

  // Mirror buttons
  mirrorSwitch?.querySelectorAll("[data-mirror]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = btn.getAttribute("data-mirror");
      if (!next || !MIRRORS[next]) return;
      currentMirror = next;
      mirrorSwitch.querySelectorAll("[data-mirror]").forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      renderPrompt();
    });
  });

  // Mode tabs
  tabAgent?.addEventListener("click", () => setMode("agent"));
  tabWeb?.addEventListener("click", () => setMode("web"));
  switchToAgentBtn?.addEventListener("click", () => setMode("agent"));

  // Main copy button
  copyMainBtn?.addEventListener("click", async () => {
    const text = buildPrompt(currentMirror);
    const ok = await copyToClipboard(text);
    const copyIcon = copyMainBtn.querySelector(".copy-icon");
    const checkIcon = copyMainBtn.querySelector(".check-icon");
    if (ok) {
      copyMainBtn.classList.add("is-copied");
      if (copyIcon) copyIcon.hidden = true;
      if (checkIcon) checkIcon.hidden = false;
      if (copyMainLabel) copyMainLabel.textContent = "已复制，直接粘贴发给你的 AI";
      showToast("口令已复制，去粘贴给你的 Agent 即可");
      clearTimeout(copyTimer);
      copyTimer = setTimeout(() => {
        copyMainBtn.classList.remove("is-copied");
        if (copyIcon) copyIcon.hidden = false;
        if (checkIcon) checkIcon.hidden = true;
        if (copyMainLabel) copyMainLabel.textContent = "一键复制给我的 Agent";
      }, 2600);
    } else {
      showToast("请长按或全选上方口令手动复制");
    }
  });

  // Starter prompt chips
  document.querySelectorAll(".starter-chip").forEach((chip) => {
    chip.addEventListener("click", async () => {
      const text = chip.getAttribute("data-prompt") || "";
      const action = chip.querySelector(".starter-chip-action");
      const ok = await copyToClipboard(text);
      if (ok) {
        chip.classList.add("is-copied");
        if (action) action.textContent = "已复制";
        showToast("已复制示例咒语");
        setTimeout(() => {
          chip.classList.remove("is-copied");
          if (action) action.textContent = "复制";
        }, 2000);
      } else {
        showToast("请手动选中文字复制");
      }
    });
  });

  // Cyber Fish Tank video controls
  toggleMuteBtn?.addEventListener("click", () => {
    if (!tankVideo) return;
    tankVideo.muted = !tankVideo.muted;
    const isMuted = tankVideo.muted;
    const iconMuted = toggleMuteBtn.querySelector(".icon-muted");
    const iconUnmuted = toggleMuteBtn.querySelector(".icon-unmuted");
    if (iconMuted) iconMuted.hidden = !isMuted;
    if (iconUnmuted) iconUnmuted.hidden = isMuted;
    if (muteLabel) muteLabel.textContent = isMuted ? "开启声音" : "静音";
    toggleMuteBtn.setAttribute("aria-label", isMuted ? "开启声音" : "静音");
    toggleMuteBtn.setAttribute("aria-pressed", String(!isMuted));
    if (!isMuted && tankVideo.paused) {
      tankVideo.play().catch(() => {});
    }
  });

  replayBtn?.addEventListener("click", () => {
    if (!tankVideo) return;
    tankVideo.currentTime = 0;
    tankVideo.play().catch(() => {});
  });

  // Sticky header border on scroll
  function onScroll() {
    header?.classList.toggle("is-scrolled", window.scrollY > 12);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Scroll reveal
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -36px 0px" }
    );
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  // Initial render
  renderPrompt();
})();
