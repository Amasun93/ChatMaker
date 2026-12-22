import * as THREE from "./vendor/three/three.module.js";
import { RoomEnvironment } from "./vendor/three/RoomEnvironment.js";

/* =====================================================================
 * ChatMaker V6 — 3D Perspective Real-Firmware ESP-Mosaico Simulator
 * Runs Dawei's ACTUAL AquariumEngine.h C++ firmware compiled to WASM
 * inside the REAL 4-part STL housing + 50mm K9 crystal prism cube.
 * Supports 2-axis dragging (Roll left/right + Pitch forward/back),
 * tap glass, scatter feed, and shake-to-switch-style.
 * ===================================================================== */

const FW_SIZE = 240;
const STYLE_NAMES = ["3D 像素", "字符鱼", "彩纸时钟", "星空时钟"];

function parseBinarySTL(buffer) {
  const view = new DataView(buffer);
  const count = view.getUint32(80, true);
  const positions = new Float32Array(count * 9);
  const normals = new Float32Array(count * 9);
  let off = 84;
  for (let i = 0; i < count; i++) {
    const nx = view.getFloat32(off, true);
    const ny = view.getFloat32(off + 4, true);
    const nz = view.getFloat32(off + 8, true);
    off += 12;
    for (let v = 0; v < 3; v++) {
      const idx = i * 9 + v * 3;
      positions[idx] = view.getFloat32(off, true);
      positions[idx + 1] = view.getFloat32(off + 4, true);
      positions[idx + 2] = view.getFloat32(off + 8, true);
      normals[idx] = nx;
      normals[idx + 1] = ny;
      normals[idx + 2] = nz;
      off += 12;
    }
    off += 2;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geo.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
  geo.computeVertexNormals();
  return geo;
}

async function loadSTL(url) {
  const res = await fetch(url, { cache: "default" });
  if (!res.ok) throw new Error(`STL HTTP ${res.status}: ${url}`);
  return parseBinarySTL(await res.arrayBuffer());
}

function addDraftEdges(mesh, opacity = 0.2, color = "#4A463F") {
  const edges = new THREE.EdgesGeometry(mesh.geometry, 32);
  mesh.add(
    new THREE.LineSegments(
      edges,
      new THREE.LineBasicMaterial({ color, transparent: true, opacity })
    )
  );
}

async function loadAquariumWasm() {
  const wasiStubs = {
    proc_exit: () => {},
    fd_write: () => 0,
    fd_read: () => 0,
    fd_close: () => 0,
    fd_seek: () => 0,
    fd_fdstat_get: () => 0,
    clock_time_get: (_id, _prec, outPtr) => {
      if (mem && outPtr) {
        new DataView(mem.buffer).setBigUint64(outPtr, BigInt(Date.now()) * 1000000n, true);
      }
      return 0;
    },
    environ_sizes_get: (countPtr, bufSizePtr) => {
      if (mem) {
        const dv = new DataView(mem.buffer);
        dv.setUint32(countPtr, 0, true);
        dv.setUint32(bufSizePtr, 0, true);
      }
      return 0;
    },
    environ_get: () => 0,
    args_sizes_get: (argcPtr, bufSizePtr) => {
      if (mem) {
        const dv = new DataView(mem.buffer);
        dv.setUint32(argcPtr, 0, true);
        dv.setUint32(bufSizePtr, 0, true);
      }
      return 0;
    },
    args_get: () => 0,
    random_get: (bufPtr, bufLen) => {
      if (mem) {
        const arr = new Uint8Array(mem.buffer, bufPtr, bufLen);
        if (crypto?.getRandomValues) crypto.getRandomValues(arr);
        else for (let i = 0; i < bufLen; i++) arr[i] = (Math.random() * 256) | 0;
      }
      return 0;
    },
  };

  let mem = null;
  const res = await fetch("assets/wasm/cyber_aquarium_fw.wasm?v=v6_261220", { cache: "default" });
  if (!res.ok) throw new Error(`WASM HTTP ${res.status}`);
  const bytes = await res.arrayBuffer();
  const { instance } = await WebAssembly.instantiate(bytes, {
    wasi_snapshot_preview1: wasiStubs,
  });
  const ex = instance.exports;
  mem = ex.memory;
  if (typeof ex._initialize === "function") ex._initialize();
  ex.fw_init();
  return {
    memory: mem,
    exports: ex,
    step: (dt) => ex.fw_step(dt),
    setTilt: (r, p, ir, ip) => ex.fw_set_tilt(r, p, ir, ip),
    tap: () => ex.fw_tap(),
    feed: () => ex.fw_feed(),
    shake: () => ex.fw_shake(),
    getStyle: () => ex.fw_get_style(),
    getFishCount: () => ex.fw_get_fish_count(),
    getRgba: () => {
      const ptr = ex.fw_pixels_ptr() >>> 0;
      return new Uint8ClampedArray(mem.buffer, ptr, FW_SIZE * FW_SIZE * 4);
    },
  };
}

function createFallbackRenderer(ctx) {
  let roll = 0, pitch = 0, style = 0, t = 0;
  const fish = [
    { x: 0.3, y: 0.56, vx: 0.16, col: "#FF7D3B" },
    { x: 0.7, y: 0.45, vx: -0.14, col: "#2563EB" },
    { x: 0.5, y: 0.68, vx: 0.12, col: "#F59E0B" },
  ];
  return {
    isFallback: true,
    step: (dt) => { t += dt; fish.forEach((f) => { f.x += f.vx * dt; if (f.x > 0.85 || f.x < 0.15) f.vx *= -1; }); },
    setTilt: (r, p) => { roll = r; pitch = p; },
    tap: () => {},
    feed: () => {},
    shake: () => { style = (style + 1) % 2; return style; },
    getStyle: () => style,
    getFishCount: () => fish.length,
    drawToCanvas: () => {
      ctx.fillStyle = "#000";
      ctx.fillRect(0, 0, FW_SIZE, FW_SIZE);
      const baseY = 48 + pitch * 26;
      ctx.strokeStyle = "#5CE1FF";
      ctx.lineWidth = 3;
      ctx.beginPath();
      for (let x = 0; x <= FW_SIZE; x += 8) {
        const y = baseY + (x - 120) * -roll * 0.6 + Math.sin(x * 0.05 + t * 3) * 3;
        if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      fish.forEach((f) => {
        ctx.fillStyle = f.col;
        ctx.fillRect(f.x * FW_SIZE - 14, f.y * FW_SIZE - 8, 28, 16);
      });
    },
  };
}

let simPromise = null;
let simApi = null;

function initRealSim3d() {
  if (simApi) {
    simApi.resize();
    return Promise.resolve(simApi);
  }
  if (simPromise) return simPromise;

  const viewport = document.getElementById("sim3dViewport");
  const canvas = document.getElementById("sim3dCanvas");
  const loadingEl = document.getElementById("sim3dLoading");
  const rollSlider = document.getElementById("simRollSlider");
  const pitchSlider = document.getElementById("simPitchSlider");
  const rollOut = document.getElementById("simRollOut");
  const pitchOut = document.getElementById("simPitchOut");
  const styleOut = document.getElementById("simStyleOut");
  const fwBadge = document.getElementById("simFwBadge");
  const btnKnock = document.getElementById("simKnockBtn");
  const btnShake = document.getElementById("simShakeBtn");
  const btnFeed = document.getElementById("simFeedBtn");
  const btnZero = document.getElementById("simZeroBtn");

  if (!viewport || !canvas) return Promise.resolve(null);

  simPromise = (async () => {
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        antialias: true,
        alpha: false,
        powerPreference: "high-performance",
      });
    } catch (err) {
      console.warn("[ChatMaker 3D Sim fallback]", err);
      if (loadingEl) loadingEl.textContent = "当前环境不支持 WebGL，无法启动 3D 仿真机";
      return null;
    }

    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#EFECE4");
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    pmrem.dispose();

    // Subtle 3D perspective studio camera showing full depth, feet & tilted prism with generous margin
    const camera = new THREE.PerspectiveCamera(28, 1.4, 1, 900);
    camera.position.set(48, 86, 216);
    camera.lookAt(0, 27, 0);

    scene.add(new THREE.HemisphereLight("#FFFFFF", "#D8CFBE", 0.96));
    const key = new THREE.DirectionalLight("#FFF7EC", 1.65);
    key.position.set(-110, 190, 150);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.radius = 4;
    const sc = 96;
    key.shadow.camera.left = -sc;
    key.shadow.camera.right = sc;
    key.shadow.camera.top = sc;
    key.shadow.camera.bottom = -sc;
    key.shadow.camera.near = 20;
    key.shadow.camera.far = 420;
    key.shadow.bias = -0.0005;
    scene.add(key);

    const rim = new THREE.DirectionalLight("#CFE6FF", 0.8);
    rim.position.set(130, 90, -110);
    scene.add(rim);

    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(520, 520),
      new THREE.ShadowMaterial({ opacity: 0.14 })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -13;
    floor.receiveShadow = true;
    scene.add(floor);

    // Subtle ground desk ring for visual tilt reference
    const deskRing = new THREE.Mesh(
      new THREE.RingGeometry(48, 50, 64),
      new THREE.MeshBasicMaterial({ color: "#C8C1B4", transparent: true, opacity: 0.45, side: THREE.DoubleSide })
    );
    deskRing.rotation.x = -Math.PI / 2;
    deskRing.position.y = -12.6;
    scene.add(deskRing);

    // Texture fed directly by AquariumEngine.h WASM 240x240 RGBA buffer
    const fwCanvas = document.createElement("canvas");
    fwCanvas.width = FW_SIZE;
    fwCanvas.height = FW_SIZE;
    const fwCtx = fwCanvas.getContext("2d");
    const fwImageData = fwCtx.createImageData(FW_SIZE, FW_SIZE);
    const fwTex = new THREE.CanvasTexture(fwCanvas);
    fwTex.colorSpace = THREE.SRGBColorSpace;
    fwTex.magFilter = THREE.NearestFilter;
    fwTex.minFilter = THREE.LinearFilter;

    // Load WASM + real 4 binary STLs in parallel
    let fw = null;
    let wasmLoaded = false;
    const stlBase = "assets/stl/";
    const [wasmRes, stlRes] = await Promise.allSettled([
      loadAquariumWasm(),
      Promise.all([
        loadSTL(stlBase + "01_mosaico_outer_chassis_V01.stl"),
        loadSTL(stlBase + "02_mosaico_top_bezel_tray_V01.stl"),
        loadSTL(stlBase + "03_mosaico_bottom_cradle_V01.stl"),
        loadSTL(stlBase + "04_mosaico_feet_tilted_9p5deg_V01.stl"),
      ]),
    ]);

    if (wasmRes.status === "fulfilled") {
      fw = wasmRes.value;
      wasmLoaded = true;
      if (fwBadge) fwBadge.textContent = "AquariumEngine.h · WASM 真实固件运行中";
    } else {
      console.warn("[ChatMaker WASM fallback]", wasmRes.reason);
      fw = createFallbackRenderer(fwCtx);
      if (fwBadge) fwBadge.textContent = "WASM 加载失败 · 演示回退模式";
    }

    if (stlRes.status !== "fulfilled") {
      console.warn("[ChatMaker 3D Sim STL failed]", stlRes.reason);
      if (loadingEl) loadingEl.textContent = "真实 3D 外壳加载失败，请刷新重试";
      return null;
    }

    const [geoChassis, geoTray, geoBottom, geoFeet] = stlRes.value;

    // Device Pivot (tilts physically around center for Roll + Pitch!)
    const devicePivot = new THREE.Group();
    devicePivot.position.y = 22;
    scene.add(devicePivot);

    // OpenSCAD Z-up -> Three.js Y-up, facing front camera cleanly
    const asmRoot = new THREE.Group();
    asmRoot.position.y = -22;
    asmRoot.rotation.x = -Math.PI / 2;
    asmRoot.rotation.z = Math.PI * 0.5;
    devicePivot.add(asmRoot);

    const matChassis = new THREE.MeshStandardMaterial({ color: "#E9E4DB", roughness: 0.54, metalness: 0.05 });
    const matTray = new THREE.MeshStandardMaterial({ color: "#D4CDC1", roughness: 0.5, metalness: 0.06 });
    const matBottom = new THREE.MeshStandardMaterial({ color: "#C2C3C6", roughness: 0.6, metalness: 0.05 });
    const matFeet = new THREE.MeshStandardMaterial({ color: "#393D44", roughness: 0.72, metalness: 0.06 });

    const meshChassis = new THREE.Mesh(geoChassis, matChassis);
    meshChassis.position.z = -21.6;
    meshChassis.castShadow = true;
    meshChassis.receiveShadow = true;
    addDraftEdges(meshChassis, 0.22);
    const chassisWrap = new THREE.Group();
    chassisWrap.rotation.x = Math.PI;
    chassisWrap.add(meshChassis);
    asmRoot.add(chassisWrap);

    const meshTray = new THREE.Mesh(geoTray, matTray);
    meshTray.position.z = 15.0;
    meshTray.castShadow = true;
    meshTray.receiveShadow = true;
    addDraftEdges(meshTray, 0.22);
    asmRoot.add(meshTray);

    const meshBottom = new THREE.Mesh(geoBottom, matBottom);
    meshBottom.castShadow = true;
    meshBottom.receiveShadow = true;
    addDraftEdges(meshBottom, 0.16);
    asmRoot.add(meshBottom);

    // Exact vertex-level tilted feet fit
    const feetInner = new THREE.Group();
    const meshFeet = new THREE.Mesh(geoFeet, matFeet);
    meshFeet.castShadow = true;
    meshFeet.receiveShadow = true;
    feetInner.add(meshFeet);
    const feetTiltRad = (-9.5 * Math.PI) / 180;
    feetInner.rotation.y = feetTiltRad;
    let exactMaxZ = -Infinity;
    const fPos = geoFeet.attributes.position;
    for (let i = 0; i < fPos.count; i++) {
      const zRot = -fPos.getX(i) * Math.sin(feetTiltRad) + fPos.getZ(i) * Math.cos(feetTiltRad);
      if (zRot > exactMaxZ) exactMaxZ = zRot;
    }
    feetInner.position.z = -exactMaxZ + 1.7;
    asmRoot.add(feetInner);

    // Inner ESP-Mosaico CoreBoard + real bottom AMOLED screen
    const mosBody = new THREE.Mesh(
      new THREE.BoxGeometry(45.19, 45.19, 11.48),
      new THREE.MeshStandardMaterial({ color: "#12151B", roughness: 0.35, metalness: 0.25 })
    );
    mosBody.position.z = 3.5 + 11.48 / 2;
    asmRoot.add(mosBody);

    const baseScreen = new THREE.Mesh(
      new THREE.PlaneGeometry(38.4, 38.4),
      new THREE.MeshBasicMaterial({ map: fwTex })
    );
    baseScreen.position.z = 15.12;
    baseScreen.rotation.z = -Math.PI / 2;
    asmRoot.add(baseScreen);

    // Dark optical backplate inside prism cavity so holographic fish pop brightly against warm-white studio!
    const prismZ = 16.05 + 25;
    const backDark = new THREE.Mesh(
      new THREE.BoxGeometry(49.2, 49.2, 49.2),
      new THREE.MeshStandardMaterial({
        color: "#090C11",
        roughness: 0.12,
        metalness: 0.15,
        transparent: true,
        opacity: 0.72,
        depthWrite: false,
      })
    );
    backDark.position.z = prismZ;
    asmRoot.add(backDark);

    // Upright Pepper's-Ghost Holographic Virtual-Image Plane inside the 50mm crystal prism
    // Using AdditiveBlending so pure black (0,0,0) disappears completely into glass!
    const holoDirect = new THREE.Mesh(
      new THREE.PlaneGeometry(44, 44),
      new THREE.MeshBasicMaterial({
        map: fwTex,
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
        side: THREE.DoubleSide,
      })
    );
    holoDirect.position.set(0, 19.2, 2.0);
    devicePivot.add(holoDirect);

    // Subtle crisp glass cube edges + 45° beam-splitter sheen
    const prismShell = new THREE.Mesh(
      new THREE.BoxGeometry(50, 50, 50),
      new THREE.MeshPhysicalMaterial({
        color: "#D6EFF8",
        roughness: 0.06,
        metalness: 0.04,
        transparent: true,
        opacity: 0.14,
        reflectivity: 0.9,
        depthWrite: false,
      })
    );
    prismShell.position.z = prismZ;
    asmRoot.add(prismShell);

    const prismEdges = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(50, 50, 50)),
      new THREE.LineBasicMaterial({ color: "#5C89A0", transparent: true, opacity: 0.68 })
    );
    prismEdges.position.z = prismZ;
    asmRoot.add(prismEdges);

    // 45° beam-splitter plane: slopes from front-top (-X, +Z) down to back-bottom (+X, -Z)
    // so upward AMOLED light (+Z) reflects 90° forward (-X) into the viewer's eye
    const diagGeo = new THREE.PlaneGeometry(49.5 * Math.SQRT2, 49.5);
    const diagPlane = new THREE.Mesh(
      diagGeo,
      new THREE.MeshBasicMaterial({
        color: "#82E6F8",
        transparent: true,
        opacity: 0.11,
        side: THREE.DoubleSide,
        depthWrite: false,
      })
    );
    diagPlane.position.z = prismZ;
    diagPlane.rotation.y = Math.PI / 4;
    diagPlane.add(
      new THREE.LineSegments(
        new THREE.EdgesGeometry(diagGeo),
        new THREE.LineBasicMaterial({ color: "#7CE4F5", transparent: true, opacity: 0.35 })
      )
    );
    asmRoot.add(diagPlane);

    // --- Physics & Interactive Drag State ---
    let targetRollDeg = 0, rollDeg = 0, rollVel = 0;
    let targetPitchDeg = 0, pitchDeg = 0, pitchVel = 0;
    let shakeAmt = 0, shakeT = 0;
    let nonBlackPixels = 0;
    let isVisible = true;
    let rafId = null;
    let lastTs = performance.now();
    let demoTimers = [];

    function updateReadouts() {
      const r = Math.round(targetRollDeg);
      const p = Math.round(targetPitchDeg);
      if (rollSlider) rollSlider.value = String(r);
      if (pitchSlider) pitchSlider.value = String(p);
      if (rollOut) rollOut.textContent = `${r > 0 ? "+" : ""}${r}°`;
      if (pitchOut) pitchOut.textContent = `${p > 0 ? "+" : ""}${p}°`;
      if (styleOut) styleOut.textContent = STYLE_NAMES[fw.getStyle() % STYLE_NAMES.length];
    }

    function applyTiltTarget(nextRoll, nextPitch, impRoll = 0, impPitch = 0) {
      targetRollDeg = Math.max(-35, Math.min(35, nextRoll));
      targetPitchDeg = Math.max(-28, Math.min(28, nextPitch));
      const rRad = (targetRollDeg * Math.PI) / 180;
      const pRad = (targetPitchDeg * Math.PI) / 180;
      fw.setTilt(Math.sin(rRad), Math.sin(pRad), impRoll, impPitch);
      updateReadouts();
    }

    function clearDemoTimers() {
      demoTimers.forEach((id) => clearTimeout(id));
      demoTimers = [];
    }

    function playIntroDemo() {
      clearDemoTimers();
      applyTiltTarget(-22, 10, -0.45, 0.25);
      demoTimers.push(setTimeout(() => applyTiltTarget(18, -8, 0.55, -0.22), 620));
      demoTimers.push(setTimeout(() => {
        applyTiltTarget(0, 0, -0.25, 0.15);
        fw.tap();
      }, 1260));
      ensureLoop();
    }

    // 2-axis diagonal drag on canvas (Roll = X, Pitch = Y); click = tap glass!
    let dragging = false, moved = false, startX = 0, startY = 0, startR = 0, startP = 0;
    canvas.addEventListener("pointerdown", (e) => {
      clearDemoTimers();
      dragging = true;
      moved = false;
      startX = e.clientX;
      startY = e.clientY;
      startR = targetRollDeg;
      startP = targetPitchDeg;
      canvas.setPointerCapture?.(e.pointerId);
    });
    canvas.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const dx = e.clientX - startX;
      const dy = e.clientY - startY;
      if (Math.hypot(dx, dy) > 5) moved = true;
      if (moved) {
        const nextR = startR + dx * 0.26;
        const nextP = startP + dy * 0.22;
        const impR = (nextR - targetRollDeg) * 0.035;
        const impP = (nextP - targetPitchDeg) * 0.035;
        applyTiltTarget(nextR, nextP, impR, impP);
      }
    });
    canvas.addEventListener("pointerup", () => {
      if (!dragging) return;
      dragging = false;
      if (!moved) {
        fw.tap();
        shakeAmt = Math.max(shakeAmt, 0.22);
      }
    });
    canvas.addEventListener("pointercancel", () => { dragging = false; });

    rollSlider?.addEventListener("input", () => {
      clearDemoTimers();
      const next = Number(rollSlider.value);
      applyTiltTarget(next, targetPitchDeg, (next - targetRollDeg) * 0.04, 0);
    });
    pitchSlider?.addEventListener("input", () => {
      clearDemoTimers();
      const next = Number(pitchSlider.value);
      applyTiltTarget(targetRollDeg, next, 0, (next - targetPitchDeg) * 0.04);
    });
    btnKnock?.addEventListener("click", () => {
      clearDemoTimers();
      fw.tap();
      shakeAmt = Math.max(shakeAmt, 0.28);
      ensureLoop();
    });
    btnShake?.addEventListener("click", () => {
      clearDemoTimers();
      fw.shake();
      shakeAmt = 1.0;
      shakeT = 0;
      updateReadouts();
      ensureLoop();
    });
    btnFeed?.addEventListener("click", () => {
      clearDemoTimers();
      fw.feed();
      ensureLoop();
    });
    btnZero?.addEventListener("click", () => {
      clearDemoTimers();
      applyTiltTarget(0, 0, 0, 0);
      ensureLoop();
    });

    function resize() {
      const w = viewport.clientWidth || 560;
      const h = viewport.clientHeight || 360;
      if (w < 10 || h < 10) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }

    if ("ResizeObserver" in window) {
      new ResizeObserver(() => {
        resize();
        renderer.render(scene, camera);
      }).observe(viewport);
    } else {
      window.addEventListener("resize", resize);
    }

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        (entries) => {
          isVisible = entries[0]?.isIntersecting ?? true;
          if (isVisible) ensureLoop();
        },
        { threshold: 0.05 }
      ).observe(viewport);
    }

    function stepAndUploadTexture(dt) {
      fw.step(dt);
      if (wasmLoaded) {
        const rgba = fw.getRgba();
        fwImageData.data.set(rgba);
        fwCtx.putImageData(fwImageData, 0, 0);
        // Sample non-black pixels cleanly every frame for diagnostic accuracy
        let lit = 0;
        for (let i = 0; i < rgba.length; i += 64) {
          if (rgba[i] + rgba[i + 1] + rgba[i + 2] > 24) lit++;
        }
        nonBlackPixels = lit * 16;
      } else {
        fw.drawToCanvas();
        nonBlackPixels = 1024;
      }
      fwTex.needsUpdate = true;
    }

    function frame(now) {
      rafId = null;
      if (!isVisible) return;
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;

      // Damped spring 3D chassis tilt
      rollVel = (rollVel + (targetRollDeg - rollDeg) * 52 * dt) * Math.exp(-8.5 * dt);
      rollDeg += rollVel * dt;
      pitchVel = (pitchVel + (targetPitchDeg - pitchDeg) * 52 * dt) * Math.exp(-8.5 * dt);
      pitchDeg += pitchVel * dt;

      let jx = 0, jz = 0;
      if (shakeAmt > 0.01) {
        shakeT += dt * 44;
        jx = Math.sin(shakeT) * 5.2 * shakeAmt;
        jz = Math.cos(shakeT * 0.9) * 0.06 * shakeAmt;
        shakeAmt *= Math.exp(-4.2 * dt);
      }

      devicePivot.position.x = jx;
      devicePivot.rotation.z = -(rollDeg * Math.PI) / 180 + jz;
      devicePivot.rotation.x = (pitchDeg * Math.PI) / 180;

      stepAndUploadTexture(dt);
      renderer.render(scene, camera);
      rafId = requestAnimationFrame(frame);
    }

    function ensureLoop() {
      if (rafId == null && isVisible) {
        lastTs = performance.now();
        rafId = requestAnimationFrame(frame);
      }
    }

    // Warm first frame
    stepAndUploadTexture(0.033);
    updateReadouts();
    resize();
    renderer.render(scene, camera);
    if (loadingEl) loadingEl.hidden = true;
    ensureLoop();

    simApi = {
      resize,
      playIntroDemo,
      setTilt: (r, p) => {
        clearDemoTimers();
        applyTiltTarget(r, p, (r - targetRollDeg) * 0.04, (p - targetPitchDeg) * 0.04);
        ensureLoop();
      },
      tap: () => fw.tap(),
      shake: () => { fw.shake(); updateReadouts(); },
      getState: () => ({
        initialized: true,
        wasmLoaded,
        rollDeg: Math.round(targetRollDeg),
        pitchDeg: Math.round(targetPitchDeg),
        styleName: STYLE_NAMES[fw.getStyle() % STYLE_NAMES.length],
        nonBlackPixels,
        fishCount: fw.getFishCount(),
      }),
    };

    window.__sim3dDebug = simApi;
    return simApi;
  })();

  return simPromise;
}

window.__initRealSim3d = initRealSim3d;
window.__sim3dPlayIntroDemo = () => {
  initRealSim3d().then((api) => api?.playIntroDemo());
};

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => {
    const chSim = document.getElementById("ch-sim");
    if (!chSim) return;
    if ("IntersectionObserver" in window) {
      const obs = new IntersectionObserver(
        (entries) => {
          if (entries.some((e) => e.isIntersecting)) {
            obs.disconnect();
            initRealSim3d();
          }
        },
        { rootMargin: "420px 0px" }
      );
      obs.observe(chSim);
    } else {
      initRealSim3d();
    }
  });
} else {
  initRealSim3d();
}
