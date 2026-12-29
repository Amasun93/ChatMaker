(() => {
  const $ = id => document.getElementById(id);
  const buttons = id => [...$(id).querySelectorAll("button")];
  function choose(id, index) {
    buttons(id).forEach((b, i) => b.setAttribute("aria-pressed", i === index));
  }
  function group(id, fn) {
    buttons(id).forEach((b, i) => b.onclick = () => { choose(id, i); fn(i); });
  }

  // Start audio only from user gestures. Sound effects and ambience share a context.
  let context, noise, volume;
  function audio() {
    try {
      context ??= new AudioContext();
      if (context.state === "suspended") context.resume().catch(() => {});
      return context;
    } catch { return null; }
  }
  function effect(freq, duration, delay = 0, click = false) {
    const ctx = audio();
    if (!ctx) return;
    const start = ctx.currentTime + delay;
    const osc = ctx.createOscillator(), env = ctx.createGain();
    osc.type = click ? "square" : "sine";
    osc.frequency.setValueAtTime(freq, start);
    if (click) osc.frequency.exponentialRampToValueAtTime(90, start + duration);
    env.gain.setValueAtTime(.085, start);
    env.gain.exponentialRampToValueAtTime(.0001, start + duration);
    osc.connect(env).connect(ctx.destination);
    osc.start(start);
    osc.stop(start + duration);
  }
  function sound(mode) {
    noise?.stop();
    noise = null;
    $("audioNote").textContent = "";
    choose("sounds",mode);
    if (!mode) return;
    const ctx = audio();
    if (!ctx) {
      choose("sounds",0);
      $("audioNote").textContent = "此浏览器无法播放合成声音。";
      return;
    }
    const rate = ctx.sampleRate;
    const buffer = ctx.createBuffer(1, rate * 8, rate);
    const data = buffer.getChannelData(0);
    let low = 0, mid = 0, slow = 0, drop = 0, pitch = 0;
    for (let i = 0; i < data.length; i++) {
      const t = i / rate, white = Math.random() * 2 - 1;
      low = .982 * low + .018 * white;
      mid = .87 * mid + .13 * white;
      slow = .998 * slow + .002 * white;
      if (mode === 1) {
        if (Math.random() < 85 / rate) { drop = .14; pitch = 900 + Math.random() * 2100; }
        data[i] = .18 * white + .28 * mid + (drop *= .994) * Math.sin(t * pitch * Math.PI * 2);
      } else if (mode === 2) {
        // Pink noise from parallel first-order filters (Paul Kellet's economical approximation).
        data[i] = .09 * white + .55 * mid + 1.6 * low + 3.6 * slow;
      } else {
        const murmur = .64 + .16 * Math.sin(4.7*t) + .12 * Math.sin(7.85*t);
        if (Math.random() < 1.4 / rate) { drop = .1; pitch = 2400 + Math.random()*900; }
        data[i] = murmur * (low + .48 * mid) + (drop *= .9993) * Math.sin(t * pitch * Math.PI * 2);
      }
    }
    noise = ctx.createBufferSource();
    noise.buffer = buffer;
    noise.loop = true;
    volume = ctx.createGain();
    volume.gain.value = $("volume").value / 100;
    noise.connect(volume).connect(ctx.destination);
    noise.start();
  }
  $("volume").oninput = e => volume?.gain.setTargetAtTime(e.target.value / 100, context.currentTime, .02);
  group("sounds", sound);

  let duration = 1500, left = duration, endTime, timer;
  function showTime() {
    const s = Math.ceil(left);
    $("time").textContent = [Math.floor(s / 60),s % 60].map(n => String(n).padStart(2,"0")).join(":");
    $("timeArc").style.strokeDashoffset = 1 - left / duration;
    $("startTimer").textContent = timer ? "暂停" : left < duration && left ? "继续" : "开始";
    $("timerNote").textContent = !s ? "时间到" : duration === 1500 ? "专注 25 分钟" : "短休息 5 分钟";
  }
  function pause(reset = false) {
    clearInterval(timer);
    timer = null;
    if (reset) left = duration;
    showTime();
  }
  $("startTimer").onclick = () => {
    if (timer) return pause();
    audio();
    if (!left) left = duration;
    endTime = Date.now() + left * 1000;
    timer = setInterval(() => {
      left = Math.max(0, (endTime - Date.now()) / 1000);
      if (!left) { pause(); effect(740,.4); } else showTime();
    }, 150);
    showTime();
  };
  $("resetTimer").onclick = () => pause(true);
  group("mode", i => { duration = i ? 300 : 1500; pause(true); });

  // Use tenths of an ampere so a load of exactly 2.0 A never trips.
  const branches = buttons("branches"), targets = [8, 15, 12, 19, 20, 16, 9, 18, 14];
  let round, score, total, deadline, gameTimer, tripped, playing;
  function renderGame() {
    $("score").textContent = score;
    $("game").classList.toggle("fault", tripped);
    $("amps").textContent = (total / 10).toFixed(1) + " A";
    $("game").querySelector(".track i").style.transform = "scaleX(" + total/23 + ")";
    $("mission").textContent = tripped ? "过载跳闸！已断电，请合闸恢复。" :
      playing ? "目标电流　" + (targets[round % targets.length] / 10).toFixed(1) + " A" :
      deadline ? "时间到，本局得分 " + score : "在 60 秒内，尽量多完成几组目标电流。";
    $("gameAction").textContent = tripped ? "合闸恢复" : playing ? "重新开始" : deadline ? "再玩一局" : "开始挑战";
    branches.forEach(b => { b.disabled = !playing || tripped; });
  }
  function disconnect() {
    total = 0;
    branches.forEach(b => b.setAttribute("aria-pressed","false"));
  }
  function updateSeconds() {
    const seconds = Math.max(0, Math.ceil((deadline - Date.now())/1000));
    $("seconds").textContent = seconds;
    if (!seconds) {
      clearInterval(gameTimer);
      playing = tripped = false;
      disconnect();
      renderGame();
    }
  }
  function resetGame(start) {
    clearInterval(gameTimer);
    playing = start;
    tripped = false;
    round = score = deadline = 0;
    $("seconds").textContent = "60";
    disconnect();
    if (start) { deadline = Date.now() + 60000; gameTimer = setInterval(updateSeconds, 150); }
    renderGame();
  }
  $("gameAction").onclick = () => {
    if (!tripped) return resetGame(true);
    updateSeconds();
    tripped = false;
    disconnect();
    renderGame();
  };
  branches.forEach(b => b.onclick = () => {
    updateSeconds();
    if (!playing || tripped) return;
    b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true");
    total = branches.reduce((n, branch) => n + (branch.getAttribute("aria-pressed")==="true" ? Number(branch.dataset.amps) : 0),0);
    if (total > 20) {
      tripped = true;
      score = Math.max(0,score-5);
      effect(170,.44);
      effect(130,.4,.2);
      disconnect();
    } else if (total === targets[round % targets.length]) {
      score += 10;
      round++;
      effect(880,.12);
    }
    renderGame();
  });
  resetGame(false);
  group("apps", i => {
    $("focusApp").hidden = !!i;
    $("game").hidden = !i;
    if (i) { sound(0); pause(); }
  });
  $("apps").closest(".studio-window").addEventListener("replay", () => {
    sound(0); pause(); resetGame(false); buttons("apps")[0].click();
  });

  let mode = 1, fault = 0;
  function sign() {
    const minutes = Number($("minutes").value), stand = minutes >= 45 && !fault;
    const state = buttons("signModes")[mode].textContent;
    $("elapsed").value = minutes + " min";
    $("reminder").textContent = fault ? "屏幕失联" : stand ? "起来走走" : "45 min 提醒";
    $("reminder").className = fault ? "offline" : stand ? "breathing" : "";
    const display = $("display");
    display.toggleAttribute("hidden", !fault && mode === 1 && !stand);
    display.querySelector("text").textContent = fault === 1 ? "" : fault ? "▒ ? ▒ #" : state;
    $("lightStrip").style.fill = fault ? "none" : ["#22c55e","#ff625b","#f59e0b"][mode];
    $("lightStrip").classList.toggle("breathing",stand);
    $("mcuDiagBox").classList.toggle("fault",!!fault);
    $("mcuDiagBox").textContent = [
      "屏幕在线 · " + state + (stand ? "。已坐满 45 分钟，呼吸灯提醒你站起来。" : "。试试拔掉 GND，看看屏幕会怎样。"),
      "黑屏 · 缺少共地，供电回路断开。先断电，把屏幕 GND 接回开发板 GND，再通电。",
      "乱码 · 数据和时钟接反，屏幕收不到指令。断电后把 SDA 接 GPIO21，SCL 接 GPIO22。"
    ][fault];
  }
  group("signModes", i => { mode = i; sign(); });
  group("faults", i => { fault = i; sign(); });
  $("minutes").oninput = sign;
  sign();

  let level = 2, muted = false, confirmed = false, opened = false, flipped = false;
  const device = $("device"), leds = [...$("leds").children];
  function indicators() {
    $("level").textContent = "亮度 / 音量 " + level + " 档";
    $("less").disabled = level === 1;
    $("more").disabled = level === 4;
    $("knob").style.setProperty("--angle", (level * 65 - 162.5) + "deg");
    device.style.setProperty("--signal", muted && !confirmed ? "#dc2626" : "#22c55e");
    leds.forEach((led,i) => led.classList.toggle("on",i < level));
    $("keyState").textContent = confirmed ? "AI 已确认" : muted ? "会议已静音" : "麦克风已开";
    $("keyState").classList.toggle("fault", muted && !confirmed);
  }
  function turn(delta) { level = Math.max(1,Math.min(4,level+delta)); indicators(); }
  $("less").onclick = () => turn(-1);
  $("more").onclick = () => turn(1);
  $("knob").onclick = () => turn(level === 4 ? -3 : 1);
  function trigger(long) {
    confirmed = long;
    if (long) { effect(880,.12); effect(1175,.15,.14); }
    else { muted = !muted; effect(1250,.043,0,true); effect(520,.03,.045,true); }
    indicators();
  }
  let held, holdTimer, long;
  function begin(key) {
    if (held) return;
    audio();
    held = key;
    long = false;
    device.classList.add("pressed");
    holdTimer = setTimeout(() => { long = true; trigger(true); },650);
  }
  function release(cancel = false) {
    if (!held) return;
    clearTimeout(holdTimer);
    held = null;
    device.classList.remove("pressed");
    if (!cancel && !long) trigger(false);
  }
  for (const button of [$("key"),$("press")]) {
    button.onpointerdown = e => {
      if (held || e.button || !e.isPrimary) return;
      button.setPointerCapture(e.pointerId);
      begin(button);
    };
    button.onpointerup = e => { if (held === button && e.isPrimary) release(); };
    button.onlostpointercapture = button.onpointercancel = button.onblur = () => { if (held === button) release(true); };
    button.oncontextmenu = e => e.preventDefault();
    button.onkeydown = e => {
      if (!["Enter"," "].includes(e.key)) return;
      e.preventDefault();
      if (!e.repeat) begin(button);
    };
    button.onkeyup = e => {
      if (!["Enter"," "].includes(e.key)) return;
      e.preventDefault();
      if (held === button) release();
    };
    button.onclick = e => { if (!e.detail && !held) trigger(false); };
  }
  addEventListener("blur", () => release(true));
  function enclosure() {
    device.classList.toggle("flipped", flipped);
    device.querySelector(".board").hidden = !opened && !flipped;
    device.querySelector(".front").hidden = opened || flipped;
    $("components").toggleAttribute("hidden", flipped);
    $("silk").toggleAttribute("hidden", !flipped);
    $("shell").textContent = opened || flipped ? "合上外壳" : "开壳看主板";
    $("flip").textContent = flipped ? "翻回正面" : "翻面看背面丝印";
  }
  $("shell").onclick = () => { opened = !opened && !flipped; flipped = false; enclosure(); };
  $("flip").onclick = () => { flipped = !flipped; enclosure(); };
  group("colors", i => {
    device.style.setProperty("--mask", ["#191c20","#104637","#f3f2eb"][i]);
    device.style.setProperty("--copper", i === 2 ? "#79511c" : "#e3bd78");
    if (!flipped) opened = true;
    enclosure();
  });
  indicators();
  enclosure();
})();
