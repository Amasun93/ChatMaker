(() => {
  const MIRRORS = {
    gitee: { url: "https://gitee.com/amasun93/ChatMaker", label: "国内镜像 · Gitee" },
    github: { url: "https://github.com/Amasun93/ChatMaker", label: "GitHub" },
  };

  function buildPrompt(mirrorKey) {
    const repoUrl = (MIRRORS[mirrorKey] || MIRRORS.gitee).url;
    const altUrl = mirrorKey === "gitee" ? MIRRORS.github.url : MIRRORS.gitee.url;
    return [
      `请从 ${repoUrl}（若较慢可换 ${altUrl}）帮我安装或更新 ChatMaker Skill：`,
      "如果已装过就更新到最新主分支并汇报这次新增了哪些能力；",
      "如果没装过就只安装 $chatmaker 唯一入口，不擅自安装额外后台服务。",
      "完成后先让我直接使用纯生成能力，等我需要编译、烧录、画板或渲染时，再提示我准备本地工具。",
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
      }, 220);
    }, 2200);
  }
  window.__cmToast = showToast;

  async function copyToClipboard(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-9999px";
    ta.style.left = "-9999px";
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
    if (ok) return true;
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return true;
      } catch (_) {
        return false;
      }
    }
    return false;
  }

  function renderPrompt() {
    const info = MIRRORS[currentMirror] || MIRRORS.gitee;
    if (promptText) promptText.textContent = buildPrompt(currentMirror);
    if (repoInlineLink) repoInlineLink.href = info.url;
  }

  function setMode(mode) {
    const isAgent = mode === "agent";
    tabAgent?.classList.toggle("is-active", isAgent);
    tabAgent?.setAttribute("aria-selected", String(isAgent));
    tabWeb?.classList.toggle("is-active", !isAgent);
    tabWeb?.setAttribute("aria-selected", String(!isAgent));
    if (panelAgent) panelAgent.hidden = !isAgent;
    if (panelWeb) panelWeb.hidden = isAgent;
    if (mirrorSwitch) mirrorSwitch.style.display = isAgent ? "inline-flex" : "none";
  }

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

  tabAgent?.addEventListener("click", () => setMode("agent"));
  tabWeb?.addEventListener("click", () => setMode("web"));
  switchToAgentBtn?.addEventListener("click", () => {
    setMode("agent");
    copyMainBtn?.focus();
  });

  copyMainBtn?.addEventListener("click", async () => {
    const ok = await copyToClipboard(buildPrompt(currentMirror));
    if (ok) {
      if (copyMainLabel) copyMainLabel.textContent = "已复制通用口令";
      showToast("已复制，直接粘贴发给你的 Agent 即可");
      clearTimeout(copyTimer);
      copyTimer = setTimeout(() => {
        if (copyMainLabel) copyMainLabel.textContent = "一键复制通用口令";
      }, 2200);
    } else {
      showToast("请手动选中下方口令复制");
    }
  });

  document.querySelectorAll(".starter-chip").forEach((chip) => {
    chip.addEventListener("click", async () => {
      const text = chip.getAttribute("data-prompt") || "";
      if (!text) return;
      const ok = await copyToClipboard(text);
      showToast(ok ? "已复制案例需求" : "请手动复制");
    });
  });

  window.addEventListener("scroll", () => {
    header?.classList.toggle("is-scrolled", window.scrollY > 12);
  }, { passive: true });

  // Active nav highlight
  const navLinks = Array.from(document.querySelectorAll(".site-nav a[data-nav]"));
  if ("IntersectionObserver" in window && navLinks.length) {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const id = en.target.id;
        navLinks.forEach((a) => a.classList.toggle("is-current", a.getAttribute("data-nav") === id));
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    navLinks.forEach((a) => {
      const sec = document.getElementById(a.getAttribute("data-nav"));
      if (sec) obs.observe(sec);
    });
  }

  renderPrompt();
})();
