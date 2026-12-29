// Each studio has a single playback clock. Both panes read the same timeline.
(() => {
  const scripts = {
    web: {
      question: "我完全不会写代码，想先在电脑上做个番茄钟配雨声白噪音，再做个 60 秒并联电路跳闸小游戏。",
      thought: "正在拆解计时和电路规则",
      reply: "两个工具放在同一页，断网也能用。",
      options: ["单文件零外链离线运行", "WebAudio 原生白噪音", "真实并联电流超载跳闸"],
      work: "正在打包并检查离线依赖",
      steps: ["搭好双标签页，接入计时和声音", "加入支路开关和 2.0 A 断路器", "打包 HTML，检查离线运行"],
      progress: ["组装计时器", "连接游戏逻辑", "检查外链依赖", "离线双击即开 · 校验通过"],
      done: "两个应用已就绪，切换标签就能玩。"
    },
    duino: {
      question: "刚买了块 ESP32 开发板，我想做个桌面「开会勿扰」状态牌，坐满 45 分钟还要呼吸提醒我站起来。",
      thought: "正在核对屏幕接口和板卡引脚",
      reply: "先模拟一次，连错线也能找到原因。",
      options: ["ESP32 + 4 线防呆接线", "久坐 45 分钟脉冲提醒", "无板先仿真再一键烧录"],
      work: "正在模拟编译和 USB-C 烧录",
      steps: ["编译三种状态与久坐提醒", "擦除扇区，写入 desk_sign_fw.bin", "核对固件，重启显示屏"],
      progress: ["编译完成 · 0 报错", "擦除 Flash 扇区", "写入 desk_sign_fw.bin", "校验通过 · 重启"],
      done: "仿真已就绪，把久坐时间拖到 45 分钟。"
    },
    pcb: {
      question: "这次想玩票大的：做个桌面实体「一键同意」大按钮，带旋钮和 4 颗灯，自己画板子、配 3D 打印外壳。",
      thought: "正在核对打板尺寸和装配空间",
      reply: "把按键、旋钮和四颗灯装进斜面外壳。",
      options: ["10×10cm 免费打板券尺寸", "Gerber 独立连通性体检", "免支撑 8° 倾角外壳"],
      work: "正在核验走线和装配间隙",
      steps: ["检查 72 × 48 mm 板框和物料", "检查铜皮连通与外壳干涉", "接入按键、旋钮和灯光反馈"],
      progress: ["核对元件位置", "提取 Gerber 铜皮", "检查外壳与按键间隙", "装配检查完成"],
      done: "桌面仿真已就绪，试试按住照片里的橙键。"
    }
  };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  document.querySelectorAll("[data-chapter]").forEach((section, index) => {
    const cfg = scripts[section.dataset.chapter];
    const studio = section.querySelector(".studio-window");
    studio.prepend(document.getElementById("chat").content.cloneNode(true));
    const find = selector => studio.querySelector(selector);
    const stage = find(".studio-stage");
    const [first, second, result] = stage.children;
    const question = find(".question"), thought = find(".thinking"), plan = find(".plan"), build = find(".build");
    const status = find(".status"), stream = find(".stream");
    const progress = find(".toolbar i"), counter = find(".counter");
    plan.querySelector("strong").textContent = cfg.reply;
    [cfg.options, cfg.steps].forEach((list, i) => {
      const ul = (i ? build : plan).querySelector("ul");
      list.forEach(text => {
        const li = document.createElement("li");
        li.textContent = text;
        ul.append(li);
      });
    });
    const ticks = [...studio.querySelectorAll("li")];
    second.insertAdjacentHTML("beforeend", '<div class="job"><span></span><output></output></div><div class="track"><i></i></div>');
    const job = find(".job span"), pct = find(".job output"), bar = find(".beat .track i");
    const skip = document.createElement("button");
    skip.className = "skip-stage";
    skip.textContent = "跳过动画 · 直接看成品";
    stage.append(skip);

    const typed = cfg.question.length * 40;
    const confirm = typed + 780, execute = confirm + 2000, end = execute + 3500;
    const marks = [confirm+330, confirm+870, confirm+1410, execute+860, execute+2250, end-420];
    let elapsed = 0, last = 0, frame, phase = "idle", visible = false;
    function draw(t) {
      const done = t >= end, working = t >= execute;
      const count = marks.filter(mark => t >= mark).length;
      const beat = done ? "result" : working ? "2" : "1";
      first.hidden = beat !== "1";
      second.hidden = beat !== "2";
      result.hidden = !done;
      skip.hidden = done;
      stage.dataset.beat = beat;
      const text = cfg.question.slice(0, 1 + Math.floor(t / 40));
      if (text !== question.textContent) question.textContent = text;
      question.classList.toggle("typing", t < typed && phase === "playing");
      thought.hidden = !(t >= typed && t < confirm || working && t < execute + 620);
      thought.textContent = working ? cfg.work : cfg.thought;
      plan.hidden = t < confirm;
      build.hidden = t < execute + 620;
      if (working) stream.append(thought);
      else plan.before(thought);
      ticks.forEach((li,i) => li.classList.toggle("checked", i < count));
      counter.textContent = "0" + (index + 1) + " / 03";
      progress.style.transform = "scaleX(" + (0.04 + .96 * t / end) + ")";
      const fraction = Math.min(1, Math.max(0, (t-execute) / 3050));
      const step = fraction < .24 ? 0 : fraction < .46 ? 1 : fraction < .98 ? 2 : 3;
      job.textContent = cfg.progress[step];
      pct.value = Math.floor(fraction * 100) + "%";
      bar.style.transform = "scaleX(" + fraction + ")";
      const label = done ? cfg.done : working ? "制作中　" + (Math.max(0,count-3)) + " / 3" : t >= confirm ? "确认细节　" + count + " / 3" : "对话演示";
      if (label !== status.textContent) status.textContent = label;
      if (working && stream.scrollHeight > stream.clientHeight) stream.scrollTop = stream.scrollHeight;
      if (done) phase = "done";
    }
    function tick(now) {
      if (!visible || phase !== "playing") return;
      elapsed += last ? Math.min(120, now - last) : 0;
      last = now;
      draw(Math.min(end, elapsed));
      if (phase === "playing") frame = requestAnimationFrame(tick);
    }
    function finish() {
      cancelAnimationFrame(frame);
      draw(end);
    }
    function play() {
      cancelAnimationFrame(frame);
      studio.dispatchEvent(new Event("replay"));
      elapsed = last = 0;
      phase = "playing";
      stream.scrollTop = 0;
      draw(0);
      frame = requestAnimationFrame(tick);
    }
    find(".replay").onclick = play;
    find(".jump").onclick = skip.onclick = finish;
    reduced.addEventListener("change", () => { if (reduced.matches) finish(); });
    draw(0);
    question.textContent = cfg.question;
    if (reduced.matches) finish();
    if (!("IntersectionObserver" in window)) { visible = true; finish(); return; }
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      cancelAnimationFrame(frame);
      last = 0;
      if (!visible) return;
      if (phase === "idle") play();
      else if (phase === "playing") frame = requestAnimationFrame(tick);
    }, {rootMargin:"-70px 0px -12% 0px"}).observe(studio);
  });
})();
