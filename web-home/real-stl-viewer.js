import * as THREE from "./vendor/three/three.module.js";
import { OrbitControls } from "./vendor/three/OrbitControls.js";
import { RoomEnvironment } from "./vendor/three/RoomEnvironment.js";

/* =====================================================================
 * ChatMaker V5 — Real Interactive 3D STL Viewer (No importmap)
 * Loads Dawei's actual 4 binary STL parts + print plate STL directly
 * with 360° mouse/touch OrbitControls, live animated pixel tank screen,
 * explode/assemble animation, and graceful fallback on WebGL failure.
 * ===================================================================== */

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

function createLiveScreen() {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 256;
  const ctx = canvas.getContext("2d");
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.center.set(0.5, 0.5);
  tex.rotation = Math.PI / 2;

  const fish = [
    { x: 0.28, y: 0.52, vx: 0.2, dir: 1, col: "#FF7D3B", stripe: "#FFFFFF", ph: 0.2 },
    { x: 0.72, y: 0.44, vx: -0.17, dir: -1, col: "#2563EB", stripe: "#FACC15", ph: 1.8 },
    { x: 0.5, y: 0.65, vx: 0.14, dir: 1, col: "#F59E0B", stripe: "#FFF5D6", ph: 3.1 },
  ];

  function drawHeart(x, y, s, alpha) {
    ctx.globalAlpha = alpha;
    ctx.fillStyle = "#F472B6";
    ctx.fillRect(x - s, y - s, s, s);
    ctx.fillRect(x + s * 0.2, y - s, s, s);
    ctx.fillRect(x - s * 1.4, y - s * 0.2, s * 2.8, s * 1.1);
    ctx.fillRect(x - s * 0.9, y + s * 0.9, s * 1.8, s * 0.8);
    ctx.fillRect(x - s * 0.35, y + s * 1.6, s * 0.7, s * 0.6);
    ctx.globalAlpha = 1;
  }

  function update(timeSec, dt) {
    ctx.fillStyle = "#04060A";
    ctx.fillRect(0, 0, 256, 256);

    // Subtle deep water wash
    const wg = ctx.createLinearGradient(0, 50, 0, 220);
    wg.addColorStop(0, "rgba(22, 84, 118, 0.42)");
    wg.addColorStop(1, "rgba(4, 6, 10, 0)");
    ctx.fillStyle = wg;
    ctx.fillRect(0, 50, 256, 170);

    // Cyan moving water surface
    ctx.strokeStyle = "#53C7F0";
    ctx.lineWidth = 4;
    ctx.beginPath();
    for (let x = 0; x <= 256; x += 8) {
      const y = 52 + Math.sin(x * 0.048 + timeSec * 2.8) * 4.5;
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Seabed + swaying seaweed + SpongeBob/Patrick pixel blocks
    ctx.fillStyle = "#2B241A";
    ctx.fillRect(0, 214, 256, 42);
    ctx.fillStyle = "#4B9B64";
    [28, 42, 212, 226].forEach((sx, idx) => {
      for (let s = 0; s < 5; s++) {
        ctx.fillRect(
          sx + Math.sin(timeSec * 2.2 + s * 0.55 + idx) * 2.5,
          206 - s * 10,
          7,
          9
        );
      }
    });
    ctx.fillStyle = "#F2C94C";
    ctx.fillRect(92, 186, 22, 24);
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(96, 191, 5, 5);
    ctx.fillRect(105, 191, 5, 5);
    ctx.fillStyle = "#EB87A2";
    ctx.fillRect(156, 188, 18, 22);

    // Bobbing jellyfish
    const jy = 86 + Math.sin(timeSec * 2.1) * 5;
    ctx.fillStyle = "#3B82F6";
    ctx.fillRect(114, jy, 28, 16);
    ctx.fillStyle = "#93C5FD";
    ctx.fillRect(120, jy - 6, 16, 6);

    // Animated fish
    for (const f of fish) {
      f.x += f.vx * dt;
      if (f.x > 0.84) {
        f.x = 0.84;
        f.vx = -Math.abs(f.vx);
        f.dir = -1;
      } else if (f.x < 0.16) {
        f.x = 0.16;
        f.vx = Math.abs(f.vx);
        f.dir = 1;
      }
      const fx = f.x * 256;
      const fy = f.y * 256 + Math.sin(timeSec * 3.1 + f.ph) * 6;
      ctx.save();
      ctx.translate(fx, fy);
      ctx.scale(f.dir, 1);
      ctx.fillStyle = f.col;
      ctx.fillRect(-16, -9, 32, 18);
      ctx.fillRect(-24, -7 + Math.sin(timeSec * 9 + f.ph) * 2.5, 8, 14);
      ctx.fillStyle = f.stripe;
      ctx.fillRect(-4, -9, 6, 18);
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(7, -5, 5, 5);
      ctx.fillStyle = "#000000";
      ctx.fillRect(9, -4, 3, 3);
      ctx.restore();
    }

    // Floating hearts
    const h1 = (timeSec * 0.45) % 1;
    const h2 = (timeSec * 0.45 + 0.5) % 1;
    drawHeart(102 + Math.sin(timeSec * 3) * 4, 152 - h1 * 48, 4.2, Math.sin(h1 * Math.PI));
    drawHeart(160 + Math.cos(timeSec * 2.6) * 4, 158 - h2 * 46, 3.8, Math.sin(h2 * Math.PI));

    tex.needsUpdate = true;
  }

  update(0, 0);
  return { texture: tex, update };
}

let initialized = false;
let initPromise = null;
let viewerApi = null;

function initRealStlViewer() {
  if (viewerApi) {
    viewerApi.resize();
    return Promise.resolve(viewerApi);
  }
  if (initPromise) return initPromise;

  const viewport = document.getElementById("stlViewport");
  const canvas = document.getElementById("stlCanvas");
  const loadingEl = document.getElementById("stlLoading");
  const fallbackImg = document.getElementById("stlFallbackImg");
  const dragHint = document.getElementById("stlDragHint");
  const slider = document.getElementById("stlExplodeSlider");
  const pctOut = document.getElementById("stlExplodePct");
  const btnExplode = document.getElementById("btnStlExplode");
  const btnAssemble = document.getElementById("btnStlAssemble");
  const btnReset = document.getElementById("btnStlReset");
  const barExplode = document.getElementById("cadBarExplode");
  const barPlate = document.getElementById("cadBarPlate");
  const barReal = document.getElementById("cadBarReal");
  const realPhotoWrap = document.getElementById("cadRealWrap");
  const subBtns = [...document.querySelectorAll("[data-cad-sub]")];

  if (!viewport || !canvas) return Promise.resolve(null);

  function showFallback(reason) {
    console.warn("[ChatMaker STL Viewer fallback]", reason);
    if (loadingEl) loadingEl.hidden = true;
    canvas.hidden = true;
    if (dragHint) dragHint.hidden = true;
    if (fallbackImg) fallbackImg.hidden = false;
  }

  initPromise = (async () => {
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        antialias: true,
        alpha: false,
        powerPreference: "high-performance",
      });
    } catch (err) {
      showFallback(err);
      return null;
    }

    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.04;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFShadowMap;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#F2EEE6");
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    pmrem.dispose();

    const camera = new THREE.PerspectiveCamera(29, 1.5, 1, 1200);
    const controls = new OrbitControls(camera, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.enableZoom = false; // Never hijack page scroll
    controls.enablePan = false;
    controls.minPolarAngle = 0.14;
    controls.maxPolarAngle = Math.PI * 0.56;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.75;

    let userHasDragged = false;
    controls.addEventListener("start", () => {
      userHasDragged = true;
      controls.autoRotate = false;
      if (dragHint) dragHint.classList.add("is-faded");
    });

    // Studio Lighting
    scene.add(new THREE.HemisphereLight("#FFFFFF", "#D5CCB9", 0.98));
    const key = new THREE.DirectionalLight("#FFF7EC", 1.72);
    key.position.set(-140, 220, 160);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.radius = 4;
    const sc = 140;
    key.shadow.camera.left = -sc;
    key.shadow.camera.right = sc;
    key.shadow.camera.top = sc;
    key.shadow.camera.bottom = -sc;
    key.shadow.camera.near = 20;
    key.shadow.camera.far = 540;
    key.shadow.bias = -0.0005;
    scene.add(key);

    const rim = new THREE.DirectionalLight("#DCEBFF", 0.85);
    rim.position.set(160, 110, -140);
    scene.add(rim);

    const fill = new THREE.DirectionalLight("#F9EEDB", 0.55);
    fill.position.set(120, -40, 120);
    scene.add(fill);

    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(700, 700),
      new THREE.ShadowMaterial({ opacity: 0.13 })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = -34;
    floor.receiveShadow = true;
    scene.add(floor);

    let geos;
    try {
      const stlBase = "assets/stl/";
      geos = await Promise.all([
        loadSTL(stlBase + "00_mosaico_print_plate_V01.stl"),
        loadSTL(stlBase + "01_mosaico_outer_chassis_V01.stl"),
        loadSTL(stlBase + "02_mosaico_top_bezel_tray_V01.stl"),
        loadSTL(stlBase + "03_mosaico_bottom_cradle_V01.stl"),
        loadSTL(stlBase + "04_mosaico_feet_tilted_9p5deg_V01.stl"),
      ]);
    } catch (err) {
      showFallback(err);
      return null;
    }

    const [geoPlate, geoChassis, geoTray, geoBottom, geoFeet] = geos;

    // --- Assembly Root (OpenSCAD Z-up -> Three.js Y-up) ---
    const asmRoot = new THREE.Group();
    asmRoot.rotation.x = -Math.PI / 2;
    asmRoot.rotation.z = Math.PI * 0.84;
    scene.add(asmRoot);

    const matChassis = new THREE.MeshStandardMaterial({ color: "#E6E1D8", roughness: 0.56, metalness: 0.05 });
    const matTray = new THREE.MeshStandardMaterial({ color: "#D3CCC1", roughness: 0.52, metalness: 0.06 });
    const matBottom = new THREE.MeshStandardMaterial({ color: "#BFC0C2", roughness: 0.62, metalness: 0.05 });
    const matFeet = new THREE.MeshStandardMaterial({ color: "#393D44", roughness: 0.72, metalness: 0.06 });

    // 1. Outer chassis
    const grpChassis = new THREE.Group();
    const meshChassis = new THREE.Mesh(geoChassis, matChassis);
    meshChassis.position.z = -21.6;
    meshChassis.castShadow = true;
    meshChassis.receiveShadow = true;
    addDraftEdges(meshChassis, 0.24);
    const chassisWrap = new THREE.Group();
    chassisWrap.rotation.x = Math.PI;
    chassisWrap.add(meshChassis);
    grpChassis.add(chassisWrap);
    asmRoot.add(grpChassis);

    // 2. Top bezel tray
    const grpTray = new THREE.Group();
    const meshTray = new THREE.Mesh(geoTray, matTray);
    meshTray.position.z = 15.0;
    meshTray.castShadow = true;
    meshTray.receiveShadow = true;
    addDraftEdges(meshTray, 0.24);
    grpTray.add(meshTray);
    asmRoot.add(grpTray);

    // 3. Bottom cradle
    const grpBottom = new THREE.Group();
    const meshBottom = new THREE.Mesh(geoBottom, matBottom);
    meshBottom.castShadow = true;
    meshBottom.receiveShadow = true;
    addDraftEdges(meshBottom, 0.16);
    grpBottom.add(meshBottom);
    asmRoot.add(grpBottom);

    // 4. Feet tilted 9.5 deg (exact vertex-level local Z fit — avoids AABB rotation bloat!)
    const grpFeet = new THREE.Group();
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
      const rx = fPos.getX(i);
      const rz = fPos.getZ(i);
      const zRot = -rx * Math.sin(feetTiltRad) + rz * Math.cos(feetTiltRad);
      if (zRot > exactMaxZ) exactMaxZ = zRot;
    }
    feetInner.position.z = -exactMaxZ + 1.7;
    grpFeet.add(feetInner);
    asmRoot.add(grpFeet);

    // 5. Reference ESP-Mosaico CoreBoard (45.19 x 45.19 x 11.48 mm)
    const grpMosaico = new THREE.Group();
    const mosBody = new THREE.Mesh(
      new THREE.BoxGeometry(45.19, 45.19, 11.48),
      new THREE.MeshStandardMaterial({ color: "#1B1F26", roughness: 0.34, metalness: 0.25 })
    );
    mosBody.position.z = 3.5 + 11.48 / 2;
    mosBody.castShadow = true;
    addDraftEdges(mosBody, 0.28, "#5E6877");
    grpMosaico.add(mosBody);

    const liveScreen = createLiveScreen();
    const screenMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(38.4, 38.4),
      new THREE.MeshBasicMaterial({ map: liveScreen.texture })
    );
    screenMesh.position.z = 3.5 + 11.48 + 0.08;
    grpMosaico.add(screenMesh);
    asmRoot.add(grpMosaico);

    // 6. Reference 50x50x50 mm K9 beam-splitter prism (crisp transparent glass, no heavy transmission FBO)
    const grpPrism = new THREE.Group();
    const prismGlass = new THREE.Mesh(
      new THREE.BoxGeometry(50, 50, 50),
      new THREE.MeshPhysicalMaterial({
        color: "#CFEBF4",
        roughness: 0.08,
        metalness: 0.04,
        transparent: true,
        opacity: 0.24,
        reflectivity: 0.9,
        depthWrite: false,
      })
    );
    prismGlass.position.z = 16.05 + 25;
    grpPrism.add(prismGlass);
    const prismEdges = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(50, 50, 50)),
      new THREE.LineBasicMaterial({ color: "#52788C", transparent: true, opacity: 0.62 })
    );
    prismEdges.position.z = 16.05 + 25;
    grpPrism.add(prismEdges);
    // 45° beam-splitter plane: slopes from front-top (-X, +Z) down to back-bottom (+X, -Z)
    // so upward AMOLED light (+Z) reflects 90° forward (-X) into the viewer's eye
    const diagGeo = new THREE.PlaneGeometry(50 * Math.SQRT2, 50);
    const diagPlane = new THREE.Mesh(
      diagGeo,
      new THREE.MeshBasicMaterial({
        color: "#6CE0F5",
        transparent: true,
        opacity: 0.2,
        side: THREE.DoubleSide,
        depthWrite: false,
      })
    );
    diagPlane.position.z = 16.05 + 25;
    diagPlane.rotation.y = Math.PI / 4;
    diagPlane.add(
      new THREE.LineSegments(
        new THREE.EdgesGeometry(diagGeo),
        new THREE.LineBasicMaterial({ color: "#7CE4F5", transparent: true, opacity: 0.32 })
      )
    );
    grpPrism.add(diagPlane);
    asmRoot.add(grpPrism);

    // --- Print Plate Root (00_mosaico_print_plate_V01.stl) ---
    const plateRoot = new THREE.Group();
    plateRoot.visible = false;
    scene.add(plateRoot);

    const bed = new THREE.Mesh(
      new THREE.BoxGeometry(196, 3, 196),
      new THREE.MeshStandardMaterial({ color: "#9C9A93", roughness: 0.85, metalness: 0.14 })
    );
    bed.position.y = -1.5;
    bed.receiveShadow = true;
    plateRoot.add(bed);
    const grid = new THREE.GridHelper(180, 12, "#78766F", "#8C8A82");
    grid.position.y = 0.08;
    plateRoot.add(grid);

    const plateParts = new THREE.Mesh(
      geoPlate,
      new THREE.MeshStandardMaterial({ color: "#F3EFE7", roughness: 0.52, metalness: 0.03 })
    );
    plateParts.rotation.x = -Math.PI / 2;
    plateParts.castShadow = true;
    plateParts.receiveShadow = true;
    addDraftEdges(plateParts, 0.2, "#4A463F");
    plateRoot.add(plateParts);

    // --- View, Explode & Guided Intro State ---
    let subMode = "explode"; // "explode" | "plate" | "real"
    let currentT = 0.85;
    let targetT = 0.85;
    let isVisible = true;
    let rafId = null;
    let lastTs = performance.now();
    let elapsed = 0;
    let introTimers = [];
    const partGroups = [grpBottom, grpMosaico, grpChassis, grpTray, grpPrism, grpFeet];

    function clearIntroTimers() {
      introTimers.forEach((id) => clearTimeout(id));
      introTimers = [];
    }

    function showAllParts() {
      partGroups.forEach((g) => { g.visible = true; });
    }

    function playBuildIntro(step) {
      clearIntroTimers();
      if (subMode !== "explode") {
        setSubMode("explode");
      }
      if (step === "assemble") {
        currentT = 0;
        targetT = 0;
        updateSliderUI(0);
        applyExplode(0);
        camera.position.set(152, 128, 166);
        controls.target.set(0, 22, 0);
        controls.update();
        partGroups.forEach((g, idx) => { g.visible = idx === 0; });
        partGroups.forEach((g, idx) => {
          if (idx === 0) return;
          const id = setTimeout(() => {
            g.visible = true;
            renderer.render(scene, camera);
          }, idx * 210);
          introTimers.push(id);
        });
        ensureLoop();
      } else if (step === "explode") {
        showAllParts();
        targetT = 0.85;
        updateSliderUI(85);
        camera.position.set(248, 188, 272);
        controls.target.set(0, 14, 0);
        controls.update();
        ensureLoop();
      } else {
        showAllParts();
        currentT = 0.85;
        targetT = 0.85;
        updateSliderUI(85);
        applyExplode(0.85);
        resetCamera("explode");
        renderer.render(scene, camera);
        ensureLoop();
      }
    }

    function applyExplode(t) {
      const gap = t * 17;
      grpPrism.position.z = gap * 2.55;
      grpTray.position.z = gap * 1.45;
      grpChassis.position.z = gap * 0.48;
      grpMosaico.position.z = -gap * 0.52;
      grpBottom.position.z = -gap * 1.52;
      grpFeet.position.z = -gap * 2.25;
      floor.position.y = subMode === "plate" ? -3.2 : -10 - gap * 2.4;
    }

    function resetCamera(forMode = subMode) {
      userHasDragged = false;
      controls.autoRotate = true;
      if (forMode === "plate") {
        camera.position.set(172, 182, 200);
        controls.target.set(0, 6, 0);
      } else {
        const d = THREE.MathUtils.lerp(195, 355, targetT);
        const cy = THREE.MathUtils.lerp(116, 196, targetT);
        const lookY = THREE.MathUtils.lerp(20, 14, targetT);
        camera.position.set(d * 0.72, cy, d * 0.78);
        controls.target.set(0, lookY, 0);
      }
      controls.update();
    }

    function resize() {
      const w = viewport.clientWidth || 560;
      const h = viewport.clientHeight || 380;
      if (w < 10 || h < 10) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }

    function setSubMode(mode) {
      subMode = mode;
      subBtns.forEach((b) => {
        const on = b.getAttribute("data-cad-sub") === mode;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      if (barExplode) barExplode.hidden = mode !== "explode";
      if (barPlate) barPlate.hidden = mode !== "plate";
      if (barReal) barReal.hidden = mode !== "real";
      if (realPhotoWrap) realPhotoWrap.hidden = mode !== "real";

      const show3d = mode !== "real";
      canvas.hidden = !show3d;
      if (dragHint) dragHint.hidden = !show3d;
      if (show3d) {
        asmRoot.visible = mode === "explode";
        plateRoot.visible = mode === "plate";
        applyExplode(currentT);
        resetCamera(mode);
        resize();
        ensureLoop();
      }
    }

    function updateSliderUI(val0to100) {
      if (slider) slider.value = String(Math.round(val0to100));
      if (pctOut) pctOut.textContent = `${Math.round(val0to100)}%`;
    }

    slider?.addEventListener("input", () => {
      const v = Number(slider.value);
      targetT = v / 100;
      currentT = targetT;
      applyExplode(currentT);
      updateSliderUI(v);
    });

    btnExplode?.addEventListener("click", () => {
      targetT = 1.0;
      updateSliderUI(100);
      if (!userHasDragged) {
        camera.position.set(270, 205, 290);
        controls.target.set(0, 14, 0);
      }
      ensureLoop();
    });

    btnAssemble?.addEventListener("click", () => {
      targetT = 0.0;
      updateSliderUI(0);
      if (!userHasDragged) {
        camera.position.set(148, 122, 160);
        controls.target.set(0, 22, 0);
      }
      ensureLoop();
    });

    btnReset?.addEventListener("click", () => {
      resetCamera(subMode);
      ensureLoop();
    });

    subBtns.forEach((b) => {
      b.addEventListener("click", () => setSubMode(b.getAttribute("data-cad-sub")));
    });

    // ResizeObserver keeps crisp canvas after chapter reveal or window resize
    if ("ResizeObserver" in window) {
      new ResizeObserver(() => {
        resize();
        if (subMode !== "real") renderer.render(scene, camera);
      }).observe(viewport);
    } else {
      window.addEventListener("resize", resize);
    }

    // IntersectionObserver pauses animation loop when offscreen
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        (entries) => {
          isVisible = entries[0]?.isIntersecting ?? true;
          if (isVisible) {
            lastTs = performance.now();
            ensureLoop();
          }
        },
        { threshold: 0.05 }
      ).observe(viewport);
    }

    function frame(now) {
      rafId = null;
      if (!isVisible || subMode === "real") return;
      const dt = Math.min((now - lastTs) / 1000, 0.05);
      lastTs = now;
      elapsed += dt;

      if (Math.abs(targetT - currentT) > 0.002) {
        currentT += (targetT - currentT) * Math.min(1, dt * 6.5);
        applyExplode(currentT);
      }
      if (subMode === "explode") {
        liveScreen.update(elapsed, dt);
      }
      controls.update();
      renderer.render(scene, camera);
      rafId = requestAnimationFrame(frame);
    }

    function ensureLoop() {
      if (rafId == null && isVisible && subMode !== "real") {
        lastTs = performance.now();
        rafId = requestAnimationFrame(frame);
      }
    }

    applyExplode(currentT);
    updateSliderUI(85);
    resetCamera("explode");
    resize();
    renderer.render(scene, camera);

    if (loadingEl) loadingEl.hidden = true;
    initialized = true;
    ensureLoop();

    viewerApi = {
      resize,
      setSubMode,
      playBuildIntro,
      setExplode: (val0to100) => {
        clearIntroTimers();
        showAllParts();
        targetT = Math.max(0, Math.min(1, val0to100 / 100));
        currentT = targetT;
        applyExplode(currentT);
        updateSliderUI(val0to100);
        renderer.render(scene, camera);
      },
      resetCamera: () => resetCamera(subMode),
      getState: () => ({
        initialized,
        subMode,
        explodePct: Math.round(currentT * 100),
        camPos: camera.position.toArray().map((n) => Number(n.toFixed(1))),
        meshCount: asmRoot.children.length,
        hasPlate: plateRoot.children.length > 0,
      }),
    };

    window.__stlViewerDebug = viewerApi;
    window.__stlViewerApi = viewerApi;
    return viewerApi;
  })();

  return initPromise;
}

window.__initRealStlViewer = initRealStlViewer;
window.__setStlSubTab = (key) => viewerApi?.setSubMode(key);

// Warm init lazily once DOM is ready so when user scrolls to Ch03 it's already instant
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => {
    const chCad = document.getElementById("ch-cad");
    if (!chCad) return;
    if ("IntersectionObserver" in window) {
      const obs = new IntersectionObserver(
        (entries) => {
          if (entries.some((e) => e.isIntersecting)) {
            obs.disconnect();
            initRealStlViewer();
          }
        },
        { rootMargin: "420px 0px" }
      );
      obs.observe(chCad);
    } else {
      initRealStlViewer();
    }
  });
} else {
  initRealStlViewer();
}
