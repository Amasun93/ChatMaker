(() => {
  "use strict";

  const MIRROR_KEY = "chatmaker_repo_mirror";
  const MIRRORS = {
    gitee: {
      git: "https://gitee.com/amasun93/ChatMaker.git",
      web: "https://gitee.com/amasun93/ChatMaker"
    },
    github: {
      git: "https://github.com/Amasun93/ChatMaker.git",
      web: "https://github.com/Amasun93/ChatMaker"
    }
  };

  const $ = (sel) => document.querySelector(sel);
  const video = $("#heroVideo");
  const soundToggle = $("#soundToggle");
  const chapterBtns = [...document.querySelectorAll("#chapterStrip .chapter-btn")];
  const promptField = $("#promptText");
  const copyBtn = $("#copyMainBtn");
  const copyFeedback = $("#copyFeedback");
  const mirrorBtns = [...document.querySelectorAll(".seg-btn[data-mirror]")];
  const repoTopLink = $("#repoTopLink");

  function safeReadMirror() {
    try {
      const saved = localStorage.getItem(MIRROR_KEY);
      return saved === "github" || saved === "gitee" ? saved : "gitee";
    } catch {
      return "gitee";
    }
  }

  function safeWriteMirror(key) {
    try {
      localStorage.setItem(MIRROR_KEY, key);
    } catch {}
  }

  function buildPrompt(key) {
    return [
      `请帮我安装或更新 ChatMaker，仓库地址是 ${MIRRORS[key].git}`,
      "先检查本机是否已安装。未安装就克隆仓库，按说明安装技能包并运行 doctor 体检。已安装就先执行 git pull 拉取最新并按需更新技能包，遇到本地改动请保留并告诉我。",
      "完成后用通俗中文问我“想先从第一阶网页小游戏、第二阶插板亮灯，还是第三阶 PCB+外壳开始？”"
    ].join("\n");
  }

  function fitPromptHeight() {
    if (!promptField) return;
    promptField.style.height = "auto";
    promptField.style.height = `${Math.max(118, promptField.scrollHeight + 4)}px`;
  }

  function setMirror(key) {
    const active = MIRRORS[key] ? key : "gitee";
    mirrorBtns.forEach((btn) => {
      const pressed = btn.dataset.mirror === active;
      btn.classList.toggle("is-active", pressed);
      btn.setAttribute("aria-pressed", String(pressed));
    });
    if (repoTopLink) repoTopLink.href = MIRRORS[active].web;
    if (promptField) {
      promptField.value = buildPrompt(active);
      fitPromptHeight();
    }
    if (copyFeedback) copyFeedback.textContent = "";
    safeWriteMirror(active);
  }

  function renderSoundButton() {
    if (!video || !soundToggle) return;
    const isOn = !video.muted;
    soundToggle.dataset.sound = isOn ? "on" : "off";
    soundToggle.setAttribute("aria-pressed", String(isOn));
    const use = soundToggle.querySelector("use");
    const label = soundToggle.querySelector("span");
    if (use) use.setAttribute("href", isOn ? "#ic-vol-on" : "#ic-vol-off");
    if (label) label.textContent = isOn ? "静音" : "开启声音 · 从头看大片";
  }

  if (video && soundToggle) {
    soundToggle.addEventListener("click", () => {
      if (video.muted) {
        video.muted = false;
        video.loop = false;
        video.currentTime = 0;
        video.play().catch(() => {});
      } else {
        video.muted = true;
      }
      renderSoundButton();
    });

    video.addEventListener("volumechange", renderSoundButton);

    video.addEventListener("timeupdate", () => {
      const t = video.currentTime || 0;
      let activeIdx = 0;
      chapterBtns.forEach((btn, idx) => {
        if (t >= Number(btn.dataset.t) - 0.12) activeIdx = idx;
      });
      chapterBtns.forEach((btn, idx) => {
        btn.classList.toggle("is-active", idx === activeIdx);
      });
    });

    chapterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = Number(btn.dataset.t);
        video.currentTime = target;
        video.muted = false;
        video.loop = false;
        video.play().catch(() => {});
        renderSoundButton();
      });
    });

    renderSoundButton();
  }

  mirrorBtns.forEach((btn) => {
    btn.addEventListener("click", () => setMirror(btn.dataset.mirror));
  });

  function selectPrompt() {
    if (!promptField) return;
    promptField.focus({ preventScroll: true });
    promptField.select();
    promptField.setSelectionRange(0, promptField.value.length);
  }

  if (copyBtn && promptField) {
    copyBtn.addEventListener("click", async () => {
      const text = promptField.value;
      let copied = false;
      promptField.readOnly = false;
      try {
        selectPrompt();
        copied = document.execCommand("copy");
      } catch {
        copied = false;
      } finally {
        promptField.readOnly = true;
      }

      if (!copied && navigator.clipboard && navigator.clipboard.writeText) {
        try {
          await navigator.clipboard.writeText(text);
          copied = true;
        } catch {
          copied = false;
        }
      }

      if (copied) {
        if (copyFeedback) copyFeedback.textContent = "已复制，粘贴给你的 AI 助手即可";
      } else {
        selectPrompt();
        if (copyFeedback) copyFeedback.textContent = "已自动全选下方文字，按 Ctrl+C 即可复制";
      }
    });
  }

  setMirror(safeReadMirror());
  window.addEventListener("resize", fitPromptHeight);
})();
