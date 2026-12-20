(() => {
  /* =================================================================
   * Chapter 01 — Agent 对话剧场 (Auto-cycle + step control)
   * ================================================================= */
  const theaterSteps = [...document.querySelectorAll("[data-agent-step]")];
  const theaterBlocks = [...document.querySelectorAll("[data-agent-panel]")];
  const theaterCard = document.getElementById("agentTheater");

  let activeStep = 2; // Show full 3-step richness on first load
  let theaterTimer = null;
  let theaterPaused = false;

  function setTheaterStep(idx, userTriggered = false) {
    activeStep = Math.max(0, Math.min(theaterSteps.length - 1, idx));
    theaterSteps.forEach((btn, i) => {
      const on = i === activeStep;
      btn.classList.toggle("is-active", on);
      btn.setAttribute("aria-selected", String(on));
    });
    theaterBlocks.forEach((el, i) => {
      el.classList.toggle("is-shown", i <= activeStep);
      el.classList.toggle("is-current", i === activeStep);
    });
    if (userTriggered) {
      theaterPaused = true;
      clearInterval(theaterTimer);
    }
  }

  if (theaterSteps.length && theaterBlocks.length) {
    setTheaterStep(2, false);
    theaterSteps.forEach((btn, i) => {
      btn.addEventListener("click", () => setTheaterStep(i, true));
    });
    theaterCard?.addEventListener("mouseenter", () => { theaterPaused = true; });
    theaterCard?.addEventListener("mouseleave", () => { theaterPaused = false; });
    theaterTimer = setInterval(() => {
      if (theaterPaused || document.hidden) return;
      setTheaterStep((activeStep + 1) % theaterSteps.length, false);
    }, 4200);
  }

  /* =================================================================
   * Chapter 02 — Apple-style Horizontal Carousel (fish.idealab.chat)
   * ================================================================= */
  const carousel = document.getElementById("webCarousel");
  const prevBtn = document.getElementById("webPrevBtn");
  const nextBtn = document.getElementById("webNextBtn");
  const webTabs = [...document.querySelectorAll("[data-web-slide]")];
  const webSlides = [...document.querySelectorAll(".carousel-slide")];

  let currentSlide = 0;

  function syncWebTab(idx) {
    currentSlide = Math.max(0, Math.min(webSlides.length - 1, idx));
    webTabs.forEach((tab, i) => {
      const on = i === currentSlide;
      tab.classList.toggle("is-active", on);
      tab.setAttribute("aria-selected", String(on));
    });
    if (prevBtn) prevBtn.disabled = currentSlide === 0;
    if (nextBtn) nextBtn.disabled = currentSlide === webSlides.length - 1;
  }

  function goToWebSlide(idx) {
    if (!carousel || !webSlides[idx]) return;
    const clamped = Math.max(0, Math.min(webSlides.length - 1, idx));
    const targetLeft = webSlides[clamped].offsetLeft - carousel.offsetLeft;
    carousel.scrollTo({ left: targetLeft, behavior: "smooth" });
    syncWebTab(clamped);
  }

  webTabs.forEach((tab, i) => tab.addEventListener("click", () => goToWebSlide(i)));
  prevBtn?.addEventListener("click", () => goToWebSlide(currentSlide - 1));
  nextBtn?.addEventListener("click", () => goToWebSlide(currentSlide + 1));

  if (carousel) {
    let scrollTick = null;
    carousel.addEventListener("scroll", () => {
      clearTimeout(scrollTick);
      scrollTick = setTimeout(() => {
        const center = carousel.scrollLeft + carousel.clientWidth * 0.45;
        let closest = 0;
        let best = Infinity;
        webSlides.forEach((s, i) => {
          const mid = (s.offsetLeft - carousel.offsetLeft) + s.offsetWidth * 0.5;
          const d = Math.abs(mid - center);
          if (d < best) { best = d; closest = i; }
        });
        syncWebTab(closest);
      }, 60);
    }, { passive: true });
    syncWebTab(0);
  }

  /* =================================================================
   * Chapter 03 — ChatCAD 3-Act Stage (Exploded Slider / Slice / Finish)
   * ================================================================= */
  const cadTabs = [...document.querySelectorAll("[data-cad-tab]")];
  const cadPanels = [...document.querySelectorAll("[data-cad-panel]")];
  const explodeSlider = document.getElementById("cadExplodeSlider");
  const explodePct = document.getElementById("cadExplodePct");
  const imgExploded = document.getElementById("cadImgExploded");
  const imgAssembled = document.getElementById("cadImgAssembled");
  const btnCadExplode = document.getElementById("btnCadExplode");
  const btnCadAssemble = document.getElementById("btnCadAssemble");
  const cadHotspots = [...document.querySelectorAll("[data-hotspot]")];
  const cadSpecTitle = document.getElementById("cadSpecTitle");
  const cadSpecDetail = document.getElementById("cadSpecDetail");

  const CAD_SPECS = {
    prism: {
      title: "50mm 分光棱镜",
      detail: "光学级无色棱镜居中嵌入顶框，形成纯黑背景下悬浮立体水体折射效果。",
      target: 100,
    },
    bezel: {
      title: "顶盖压框",
      detail: "42.4 × 42.4 mm 精密开窗，内壁可贴哑光黑胶带消除白边反光。",
      target: 92,
    },
    chassis: {
      title: "倒角主外壳",
      detail: "0.2 mm 装配公差，正面预留散热与声学槽口，免支撑一体成型。",
      target: 88,
    },
    pcb: {
      title: "ESP-Mosaico 主板",
      detail: "内置 Wi-Fi、QMI8658 六轴 IMU 与方屏接口，直插底座槽位免飞线。",
      target: 100,
    },
    feet: {
      title: "防滑撑脚与底托",
      detail: "卡扣式快拆底盖配 9.5° 仰角脚垫，放工位桌面平视最舒服。",
      target: 85,
    },
  };

  function applyExplodeVisual(pct) {
    const clamped = Math.max(0, Math.min(100, Number(pct)));
    const t = clamped / 100;
    if (explodeSlider) explodeSlider.value = String(clamped);
    if (explodePct) explodePct.textContent = `${Math.round(clamped)}%`;
    if (imgExploded) {
      imgExploded.style.opacity = t.toFixed(3);
      imgExploded.style.transform = `scale(${(0.965 + t * 0.035).toFixed(4)}) translateY(${((1 - t) * 14).toFixed(1)}px)`;
    }
    if (imgAssembled) {
      imgAssembled.style.opacity = (1 - t).toFixed(3);
      imgAssembled.style.transform = `scale(${(1 + t * 0.025).toFixed(4)}) translateY(${(t * -10).toFixed(1)}px)`;
    }
    if (btnCadExplode) btnCadExplode.classList.toggle("is-active", clamped >= 70);
    if (btnCadAssemble) btnCadAssemble.classList.toggle("is-active", clamped <= 30);
  }

  let explodeAnim = null;
  function animateExplodeTo(target) {
    cancelAnimationFrame(explodeAnim);
    const start = Number(explodeSlider?.value ?? 100);
    const startTime = performance.now();
    const dur = 420;
    function step(now) {
      const p = Math.min(1, (now - startTime) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      applyExplodeVisual(start + (target - start) * eased);
      if (p < 1) explodeAnim = requestAnimationFrame(step);
    }
    explodeAnim = requestAnimationFrame(step);
  }

  cadTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const key = tab.getAttribute("data-cad-tab");
      cadTabs.forEach((t) => {
        const on = t === tab;
        t.classList.toggle("is-active", on);
        t.setAttribute("aria-selected", String(on));
      });
      cadPanels.forEach((p) => {
        p.hidden = p.getAttribute("data-cad-panel") !== key;
      });
    });
  });

  explodeSlider?.addEventListener("input", () => {
    cancelAnimationFrame(explodeAnim);
    applyExplodeVisual(explodeSlider.value);
  });
  btnCadExplode?.addEventListener("click", () => animateExplodeTo(100));
  btnCadAssemble?.addEventListener("click", () => animateExplodeTo(0));

  cadHotspots.forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-hotspot");
      const spec = CAD_SPECS[key];
      if (!spec) return;
      cadHotspots.forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      if (cadSpecTitle) cadSpecTitle.textContent = spec.title;
      if (cadSpecDetail) cadSpecDetail.textContent = spec.detail;
      animateExplodeTo(spec.target);
    });
  });

  applyExplodeVisual(100);

  /* =================================================================
   * Chapter 04 — ESP-Mosaico Physical Gravity-Coupled Simulator
   * ================================================================= */
  const simCanvas = document.getElementById("mosaicoSimCanvas");
  const deviceUnit = document.getElementById("mosaicoDevice");
  const deviceShadow = document.getElementById("mosaicoShadow");
  const tiltSlider = document.getElementById("simTiltSlider");
  const tiltValEl = document.getElementById("simTiltVal");
  const imuGEl = document.getElementById("simImuG");
  const styleValEl = document.getElementById("simStyleVal");
  const serialEl = document.getElementById("simSerial");
  const btnSimKnock = document.getElementById("btnSimKnock");
  const btnSimShake = document.getElementById("btnSimShake");
  const btnSimFeed = document.getElementById("btnSimFeed");
  const btnSimLevel = document.getElementById("btnSimLevel");

  function fmtTs() {
    const d = new Date();
    return `${String(d.getMinutes()).padStart(2, "0")}:${String(d.getSeconds()).padStart(2, "0")}.${String(Math.floor(d.getMilliseconds() / 10)).padStart(2, "0")}`;
  }

  function initMosaicoSim() {
    if (!simCanvas) return;
    const ctx = simCanvas.getContext("2d");
    const W = simCanvas.width;
    const H = simCanvas.height;

    let targetTilt = 0; // degrees (-35 .. +35)
    let tiltDeg = 0;
    let tiltVel = 0;
    let sloshAngle = 0;
    let sloshVel = 0;
    let waveAmp = 3.2;
    let shakePower = 0;
    let shakeTime = 0;
    let dizzyTimer = 0;
    let currentG = 1.00;
    let styleMode = "stack"; // "stack" | "ascii"
    let t = 0;
    let lastTs = performance.now();

    const logs = [
      "[boot] ESP-Mosaico QMI8658 ready",
      "[disp] 50mm prism horizon coupled",
    ];
    function pushLog(msg) {
      logs.push(`[${fmtTs()}] ${msg}`);
      while (logs.length > 3) logs.shift();
      if (serialEl) serialEl.textContent = logs.join("\n");
    }
    if (serialEl) serialEl.textContent = logs.join("\n");

    const fish = [
      { x: 0.24, y: 0.56, vx: 0.16, dir: 1, kind: "clown", s: 1.0, phase: 0.3 },
      { x: 0.72, y: 0.44, vx: -0.14, dir: -1, kind: "tang", s: 0.94, phase: 1.7 },
      { x: 0.48, y: 0.68, vx: 0.11, dir: 1, kind: "neon", s: 0.85, phase: 3.1 },
      { x: 0.62, y: 0.72, vx: -0.10, dir: -1, kind: "gold", s: 1.04, phase: 4.5 },
    ];
    const pellets = [];
    const particles = []; // hearts, swirls, droplets

    function spawnBurst(type, count, originX = W * 0.5, originY = H * 0.45) {
      for (let i = 0; i < count; i++) {
        particles.push({
          type,
          x: originX + (Math.random() - 0.5) * 140,
          y: originY + (Math.random() - 0.5) * 55,
          vx: (Math.random() - 0.5) * (type === "spark" ? 130 : 32),
          vy: type === "drop" ? -50 - Math.random() * 55 : -30 - Math.random() * 28,
          life: 1,
          color: ["#38BDF8", "#F472B6", "#FBBF24", "#34D399"][i % 4],
          phase: Math.random() * 6,
        });
      }
    }

    function doKnock() {
      waveAmp = Math.min(18, waveAmp + 9);
      sloshVel += (Math.random() > 0.5 ? 1 : -1) * 1.4;
      currentG = 1.95 + Math.random() * 0.55;
      spawnBurst("heart", 5, W * 0.5, H * 0.56);
      spawnBurst("drop", 8, W * 0.5, H * 0.28);
      pushLog(`IMU_TAP g=${currentG.toFixed(2)} -> wave+hearts()`);
    }

    function doFeed() {
      for (let i = 0; i < 6; i++) {
        pellets.push({
          x: W * (0.22 + i * 0.11 + (Math.random() - 0.5) * 0.04),
          y: H * 0.22,
          vy: 18 + Math.random() * 14,
          alive: true,
        });
      }
      spawnBurst("heart", 3, W * 0.5, H * 0.48);
      pushLog("CMD_FEED pellets=6");
    }

    function doShake() {
      shakePower = 1.0;
      shakeTime = 0;
      dizzyTimer = 2.1;
      waveAmp = 22;
      sloshVel += (Math.random() > 0.5 ? 1 : -1) * 3.6;
      currentG = 2.85 + Math.random() * 0.7;
      styleMode = styleMode === "stack" ? "ascii" : "stack";
      if (styleValEl) styleValEl.textContent = styleMode === "stack" ? "3D 像素堆叠" : "高亮字符鱼";
      spawnBurst("spark", 18, W * 0.5, H * 0.48);
      spawnBurst("swirl", 4, W * 0.5, H * 0.54);
      pushLog(`SHAKE_EGG style=${styleMode}`);
    }

    function setTilt(deg) {
      targetTilt = Math.max(-35, Math.min(35, deg));
      if (tiltSlider) tiltSlider.value = String(Math.round(targetTilt));
      if (tiltValEl) tiltValEl.textContent = `${targetTilt > 0 ? "+" : ""}${Math.round(targetTilt)}°`;
    }

    tiltSlider?.addEventListener("input", () => {
      const next = Number(tiltSlider.value);
      const delta = next - targetTilt;
      sloshVel += delta * 0.04;
      waveAmp = Math.min(14, waveAmp + Math.abs(delta) * 0.15);
      setTilt(next);
    });

    btnSimKnock?.addEventListener("click", doKnock);
    btnSimFeed?.addEventListener("click", doFeed);
    btnSimShake?.addEventListener("click", doShake);
    btnSimLevel?.addEventListener("click", () => {
      setTilt(0);
      pushLog("CAL_ZERO roll=0.0°");
    });

    // Direct drag-to-tilt & click-to-knock on hardware screen
    let dragging = false;
    let moved = false;
    let dragStartX = 0;
    let dragStartTilt = 0;

    deviceUnit?.addEventListener("pointerdown", (e) => {
      dragging = true;
      moved = false;
      dragStartX = e.clientX;
      dragStartTilt = targetTilt;
      deviceUnit.setPointerCapture?.(e.pointerId);
    });
    deviceUnit?.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const dx = e.clientX - dragStartX;
      if (Math.abs(dx) > 5) moved = true;
      if (moved) {
        setTilt(dragStartTilt + dx * 0.28);
      }
    });
    deviceUnit?.addEventListener("pointerup", () => {
      if (!dragging) return;
      dragging = false;
      if (!moved) doKnock();
    });
    deviceUnit?.addEventListener("pointercancel", () => {
      dragging = false;
    });

    function drawPixelFish(x, y, dir, kind, s, wobble) {
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(dir * s, s);
      const palette = {
        clown: ["#FF7326", "#FFFFFF", "#FF9A52"],
        tang: ["#2176FF", "#FFE14D", "#1242A8"],
        neon: ["#00D2FF", "#FF4081", "#0C4A6E"],
        gold: ["#FF9F1C", "#FFE8B6", "#D95D24"],
      }[kind] || ["#FF7326", "#FFFFFF", "#FF9A52"];

      // Layered sprite-stacking depth shadow
      ctx.fillStyle = "rgba(0,0,0,0.45)";
      ctx.fillRect(-16, -6, 32, 16);

      // Tail wag
      const wag = Math.sin(wobble) * 3;
      ctx.fillStyle = palette[2];
      ctx.fillRect(-25, -8 + wag, 9, 16);
      ctx.fillRect(-29, -5 + wag, 4, 10);

      // Volumetric body slices
      ctx.fillStyle = palette[2];
      ctx.fillRect(-14, -12, 26, 4);
      ctx.fillRect(-12, 8, 22, 4);
      ctx.fillStyle = palette[0];
      ctx.fillRect(-17, -9, 34, 18);
      ctx.fillRect(-13, -11, 26, 22);

      // Stripe
      ctx.fillStyle = palette[1];
      ctx.fillRect(-4, -10, 6, 20);
      if (kind === "clown") ctx.fillRect(6, -8, 4, 16);

      // Eye
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(9, -5, 5, 5);
      ctx.fillStyle = "#0A0A0C";
      ctx.fillRect(11, -4, 3, 3);
      ctx.restore();
    }

    function drawAsciiFish(x, y, dir, s, kind) {
      const colors = { clown: "#FF9F43", tang: "#54A0FF", neon: "#00D2D3", gold: "#FECA57" };
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(dir, 1);
      ctx.font = `700 ${Math.round(16 * s)}px ui-monospace, SFMono-Regular, Menlo, monospace`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillStyle = colors[kind] || "#7BED9F";
      ctx.shadowColor = colors[kind] || "#7BED9F";
      ctx.shadowBlur = 10;
      ctx.fillText(dizzyTimer > 0 ? "><(x>" : "><((o>", 0, 0);
      ctx.restore();
    }

    function drawHeart(x, y, sz, alpha) {
      ctx.globalAlpha = Math.max(0, alpha);
      ctx.fillStyle = "#F472B6";
      ctx.fillRect(x - sz, y - sz, sz, sz);
      ctx.fillRect(x + sz * 0.2, y - sz, sz, sz);
      ctx.fillRect(x - sz * 1.4, y - sz * 0.15, sz * 2.8, sz * 1.05);
      ctx.fillRect(x - sz * 0.9, y + sz * 0.9, sz * 1.8, sz * 0.8);
      ctx.fillRect(x - sz * 0.35, y + sz * 1.65, sz * 0.7, sz * 0.6);
      ctx.globalAlpha = 1;
    }

    function frame(now) {
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;
      t += dt;

      // Damped tilt spring
      const tiltForce = (targetTilt - tiltDeg) * 42;
      tiltVel = (tiltVel + tiltForce * dt) * Math.exp(-7 * dt);
      tiltDeg += tiltVel * dt;

      // Damped slosh water spring (counter-rotates against chassis)
      const sloshForce = (-sloshAngle) * 26;
      sloshVel = (sloshVel + sloshForce * dt) * Math.exp(-3.4 * dt);
      sloshAngle += sloshVel * dt;
      waveAmp = 3.0 + (waveAmp - 3.0) * Math.exp(-1.9 * dt);
      currentG = 1.0 + (currentG - 1.0) * Math.exp(-2.6 * dt);
      if (dizzyTimer > 0) dizzyTimer = Math.max(0, dizzyTimer - dt);

      // Optional shake jitter on device shell
      let shakeX = 0;
      let shakeRot = 0;
      if (shakePower > 0.01) {
        shakeTime += dt * 42;
        shakeX = Math.sin(shakeTime) * 14 * shakePower;
        shakeRot = Math.cos(shakeTime * 0.85) * 6 * shakePower;
        shakePower *= Math.exp(-3.8 * dt);
      }

      if (deviceUnit) {
        deviceUnit.style.transform = `translateX(${shakeX.toFixed(1)}px) rotate(${(tiltDeg + shakeRot).toFixed(2)}deg)`;
      }
      if (deviceShadow) {
        deviceShadow.style.transform = `translateX(${(-tiltDeg * 1.4 + shakeX * 0.6).toFixed(1)}px) scaleX(${(1 - Math.abs(tiltDeg) * 0.005).toFixed(3)})`;
      }
      if (imuGEl) imuGEl.textContent = `${currentG.toFixed(2)} g`;

      // Pure black OLED screen (matches real 50mm prism spec)
      ctx.fillStyle = "#000000";
      ctx.fillRect(0, 0, W, H);

      // Compute gravity-coupled water horizon in screen coordinates
      const rad = ((-tiltDeg * Math.PI) / 180) + sloshAngle * 0.22;
      const waterCenterY = H * 0.29;

      // Helper: water surface Y at given X
      function surfaceYAt(x) {
        return waterCenterY + Math.tan(rad) * (x - W * 0.5) + Math.sin(x * 0.032 + t * 3.1) * waveAmp;
      }

      // Clip inside rotated liquid body
      ctx.save();
      ctx.beginPath();
      for (let x = -20; x <= W + 20; x += 12) {
        const y = surfaceYAt(x);
        if (x === -20) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.lineTo(W + 40, H + 40);
      ctx.lineTo(-40, H + 40);
      ctx.closePath();

      // Subtle deep glow near bottom inside liquid
      const waterGrad = ctx.createLinearGradient(0, waterCenterY, 0, H);
      waterGrad.addColorStop(0, "rgba(18, 52, 74, 0.36)");
      waterGrad.addColorStop(0.4, "rgba(0, 0, 0, 0.0)");
      waterGrad.addColorStop(1, "rgba(0, 0, 0, 0.0)");
      ctx.fillStyle = waterGrad;
      ctx.fill();
      ctx.clip();

      // Subtle seabed decor fixed inside tank
      ctx.fillStyle = "#3E9B60";
      [42, 58, W - 56, W - 38].forEach((sx, i) => {
        for (let seg = 0; seg < 7; seg++) {
          const sway = Math.sin(t * 2.2 + seg * 0.55 + i) * 3.5;
          ctx.fillRect(sx + sway, H - 30 - seg * 11, 7, 10);
        }
      });

      // Pineapple house + SpongeBob silhouette + Squidward house
      ctx.fillStyle = "#E88B2E";
      ctx.fillRect(92, H - 56, 26, 36);
      ctx.fillStyle = "#48A860";
      ctx.fillRect(96, H - 68, 18, 12);
      ctx.fillStyle = "#FFE066";
      ctx.fillRect(101, H - 40, 8, 12);

      ctx.fillStyle = "#F7DC4F";
      ctx.fillRect(156, H - 44, 24, 24);
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(160, H - 39, 6, 6);
      ctx.fillRect(170, H - 39, 6, 6);
      ctx.fillStyle = "#8D5524";
      ctx.fillRect(156, H - 22, 24, 6);

      ctx.fillStyle = "#5F7D8A";
      ctx.fillRect(W - 128, H - 62, 26, 44);
      ctx.fillStyle = "#3D5560";
      ctx.fillRect(W - 120, H - 46, 10, 12);

      // Floor sand line
      ctx.fillStyle = "#2E271E";
      ctx.fillRect(0, H - 20, W, 20);

      // Pellets drop along gravity direction
      const gx = Math.sin(rad);
      const gy = Math.cos(rad);
      pellets.forEach((p) => {
        if (!p.alive) return;
        p.x -= gx * p.vy * dt;
        p.y += gy * p.vy * dt;
        if (p.y > H - 24) { p.y = H - 24; p.vy = 0; }
        p.x = Math.max(16, Math.min(W - 16, p.x));
        ctx.fillStyle = "#F6C244";
        ctx.fillRect(p.x - 3, p.y - 3, 6, 6);
      });

      // Jellyfish floating
      const jx = W * 0.5 + Math.cos(t * 0.9) * 38 - tiltDeg * 1.1;
      const jy = Math.max(surfaceYAt(jx) + 46, H * 0.36 + Math.sin(t * 1.9) * 10);
      ctx.fillStyle = "#5DA9FF";
      ctx.fillRect(jx - 13, jy - 9, 26, 13);
      ctx.fillStyle = "#B6D8FF";
      ctx.fillRect(jx - 8, jy - 13, 16, 4);
      ctx.fillStyle = "#A78BFA";
      ctx.fillRect(jx - 9, jy + 5, 2, 13);
      ctx.fillRect(jx - 1, jy + 5, 2, 15);
      ctx.fillRect(jx + 7, jy + 5, 2, 11);

      // Fish constrained strictly inside tilted water body
      fish.forEach((f) => {
        let fx = f.x * W;
        let fy = f.y * H;

        // Drift horizontally with slosh push
        f.x += (f.vx + sloshAngle * 0.25) * dt;
        if (f.x > 0.87) { f.x = 0.87; f.vx = -Math.abs(f.vx); f.dir = -1; }
        else if (f.x < 0.13) { f.x = 0.13; f.vx = Math.abs(f.vx); f.dir = 1; }

        fx = f.x * W;
        const minY = surfaceYAt(fx) + 26;
        fy = Math.max(minY, Math.min(H - 40, fy + Math.sin(t * 2.8 + f.phase) * 7));

        // Eat pellets if close
        for (const p of pellets) {
          if (p.alive && Math.hypot(p.x - fx, p.y - fy) < 26) {
            p.alive = false;
            spawnBurst("heart", 1, fx, fy - 18);
          }
        }

        if (styleMode === "stack") {
          drawPixelFish(fx, fy, f.dir, f.kind, f.s, t * 7 + f.phase);
        } else {
          drawAsciiFish(fx, fy, f.dir, f.s, f.kind);
        }
      });

      for (let i = pellets.length - 1; i >= 0; i--) {
        if (!pellets[i].alive) pellets.splice(i, 1);
      }

      // Rising micro bubbles along inverted gravity vector
      ctx.fillStyle = "rgba(147, 224, 255, 0.55)";
      for (let i = 0; i < 8; i++) {
        const bx = 50 + i * 48 - tiltDeg * 0.7;
        const by = H - 30 - ((t * 36 + i * 52) % (H - 110));
        if (by > surfaceYAt(bx) + 6) {
          ctx.fillRect(bx, by, 3, 3);
        }
      }

      ctx.restore();

      // Crisp double-edge perspective water surface line
      ctx.strokeStyle = "rgba(83, 199, 240, 0.35)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (let x = 0; x <= W; x += 10) {
        const y = surfaceYAt(x) + 6;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      ctx.strokeStyle = "#5CE1FF";
      ctx.lineWidth = 2.8;
      ctx.beginPath();
      for (let x = 0; x <= W; x += 8) {
        const y = surfaceYAt(x);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Particles (hearts, droplets, shake sparkles, dizzy swirls)
      for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        if (p.type === "drop") p.vy += 170 * dt;
        p.life -= dt * (p.type === "spark" ? 1.25 : 0.62);
        if (p.life <= 0) {
          particles.splice(i, 1);
          continue;
        }
        if (p.type === "heart") {
          drawHeart(p.x + Math.sin(t * 4 + p.phase) * 4, p.y, 4.2, p.life);
        } else if (p.type === "swirl") {
          ctx.globalAlpha = Math.max(0, p.life);
          ctx.font = "700 13px ui-monospace, monospace";
          ctx.fillStyle = "#FDE047";
          ctx.fillText("@", p.x, p.y);
          ctx.globalAlpha = 1;
        } else {
          ctx.globalAlpha = Math.max(0, p.life);
          ctx.fillStyle = p.type === "drop" ? "#7DD3FC" : p.color;
          ctx.fillRect(p.x - 2, p.y - 2, 4.5, 4.5);
          ctx.globalAlpha = 1;
        }
      }

      requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
  }

  initMosaicoSim();
})();
