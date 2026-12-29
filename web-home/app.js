(() => {
  const byId = id => document.getElementById(id);
  const menu = byId("menu"), nav = byId("navigation");
  function openMenu(open) {
    menu.setAttribute("aria-expanded", open);
    menu.setAttribute("aria-label", open ? "收起导航" : "展开导航");
    nav.classList.toggle("open", open);
  }
  menu.onclick = () => openMenu(!nav.classList.contains("open"));
  document.addEventListener("click", e => { if (!menu.contains(e.target)) openMenu(false); });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && nav.classList.contains("open")) { openMenu(false); menu.focus(); }
  });
  const links = [...nav.querySelectorAll("a")];
  const sections = links.map(link => document.querySelector(link.hash));
  function highlight() {
    let current = sections.findLastIndex(section => section.getBoundingClientRect().top <= innerHeight * .4);
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 1) current = links.length - 1;
    links.forEach((link,i) => {
      if (i === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  addEventListener("scroll", highlight, {passive:true});
  highlight();

  const urls = {
    gitee: "https://gitee.com/amasun93/ChatMaker.git",
    github: "https://github.com/Amasun93/ChatMaker.git"
  };
  const field = byId("promptText"), feedback = byId("copyStatus"), initial = feedback.textContent;
  const mirrors = [...document.querySelectorAll("[data-mirror]")];
  function fit() {
    field.style.height = "auto";
    field.style.height = field.scrollHeight + 2 + "px";
  }
  function setMirror(key) {
    mirrors.forEach(b => b.setAttribute("aria-pressed", b.dataset.mirror === key));
    field.value = [
      "请帮我安装或更新 ChatMaker，仓库地址是 " + urls[key],
      "先检查本机是否已安装。未安装就克隆仓库，按仓库说明安装 ChatMaker 技能包并运行 doctor 体检。已安装就先在原仓库执行 git pull，再按需更新技能包。遇到本地改动或冲突请保留并告诉我。",
      "完成后用通俗中文问我“想先从第一阶网页小游戏、第二阶插板亮灯，还是第三阶 PCB+外壳开始？”"
    ].join("\n");
    feedback.textContent = initial;
    fit();
  }
  mirrors.forEach(b => b.onclick = () => setMirror(b.dataset.mirror));
  setMirror("gitee");
  addEventListener("resize", fit);
  function selectText() {
    field.focus({preventScroll:true});
    field.select();
    field.setSelectionRange(0, field.value.length);
  }
  byId("copyMainBtn").onclick = async () => {
    const text = field.value;
    let ok = false;
    try {
      field.readOnly = false;
      selectText();
      ok = document.execCommand("copy");
    } catch {} finally { field.readOnly = true; }
    if (!ok) {
      try { await navigator.clipboard.writeText(text); ok = true; } catch {}
    }
    if (field.value !== text) return;
    if (!ok) selectText();
    feedback.textContent = ok ? "已复制，粘贴给你的 AI 助手即可。" : "已自动全选下方文字，按 Ctrl+C 即可复制";
  };

  const video = byId("tankVideo");
  const play = () => video.play().catch(() => { video.controls = true; });
  let paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
  byId("playVideo").onclick = () => {
    paused = !video.paused;
    if (paused) video.pause(); else play();
  };
  video.onplay = () => byId("playVideo").textContent = "暂停";
  video.onpause = () => byId("playVideo").textContent = "播放";
  byId("toggleMuteBtn").onclick = () => {
    video.muted = !video.muted;
    byId("toggleMuteBtn").textContent = video.muted ? "开启声音" : "静音";
    if (!video.muted) { paused = false; play(); }
  };
  byId("replayBtn").onclick = () => { paused = false; video.currentTime = 0; play(); };
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) video.pause();
      else if (!paused) play();
    }).observe(video);
  }

  function imageViewer() {
    const photo = byId("stlFallbackImg"), slider = byId("stlExplodeSlider");
    function setPosition(n) {
      slider.value = n;
      byId("stlExplodePct").textContent = n + "%";
      photo.src = "assets/cad_frames/stl_" + String(Math.round(n/10)).padStart(2,"0") + ".jpg";
    }
    slider.oninput = () => setPosition(slider.value);
    byId("btnStlExplode").onclick = () => setPosition(100);
    byId("btnStlAssemble").onclick = () => setPosition(0);
    byId("btnStlReset").onclick = () => setPosition(85);
    const buttons = [...document.querySelectorAll("[data-cad-sub]")];
    buttons.forEach((b,i) => b.onclick = () => {
      buttons.forEach((el,n) => el.setAttribute("aria-pressed", n === i));
      ["cadBarExplode","cadBarPlate","cadBarReal"].forEach((id,n) => byId(id).hidden = n !== i);
      photo.hidden = i === 2;
      byId("cadRealWrap").hidden = i !== 2;
      if (i === 1) photo.src = "assets/cad_frames/stl_plate.jpg";
      else setPosition(slider.value);
    });
    byId("stlLoading").hidden = byId("stlCanvas").hidden = true;
    byId("stlDragHint").hidden = false;
    byId("stlDragHint").textContent = "WebGL 不可用 · 分帧预览";
    buttons[0].click();
  }
  async function loadLab() {
    try {
      if (location.protocol === "file:") {
        await new Promise((resolve, reject) => {
          const script = document.createElement("script");
          script.onload = resolve;
          script.onerror = reject;
          script.src = "aquarium.offline.js";
          document.head.append(script);
        });
      } else {
        await Promise.all([import("./real-stl-viewer.js"), import("./real-sim-3d.js")]);
      }
    } catch { /* Surface load failures independently below. */ }
    const [cad, sim] = await Promise.allSettled([
      window.__initRealStlViewer?.(), window.__initRealSim3d?.()
    ]);
    if (!cad.value) imageViewer();
    if (!sim.value) {
      byId("sim3dLoading").textContent = "仿真机未能启动，请使用支持 WebGL 2 的浏览器。";
      byId("simFwBadge").textContent = "固件未运行";
      document.querySelectorAll("#ch-sim button,#ch-sim input").forEach(el => el.disabled = true);
    }
  }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry], observer) => {
      if (entry.isIntersecting) { observer.disconnect(); loadLab(); }
    }, {rootMargin:"600px 0px"}).observe(byId("aquarium"));
  } else loadLab();
})();
