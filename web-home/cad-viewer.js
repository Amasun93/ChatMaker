import * as THREE from 'three';
import { OrbitControls } from './vendor/three/OrbitControls.js';
import { RoomEnvironment } from './vendor/three/RoomEnvironment.js';

const stage = document.getElementById('cadStage');
const canvas = document.getElementById('cadCanvas');
const fallback = document.getElementById('cadFallback');
const slider = document.getElementById('explodeSlider');
const percentEl = document.getElementById('explodePercent');
const btnExplode = document.getElementById('btnExplode');
const btnAssemble = document.getElementById('btnAssemble');
const btnReset = document.getElementById('btnResetView');
const layerBtns = [...document.querySelectorAll('[data-layer]')];
const layerNote = document.getElementById('cadLayerNote');

const LAYER_META = {
  lid: {
    label: '顶盖 · 雾面柔光盖',
    desc: '顶部半透柔光压盖，柔化亚克力边缘折射，防尘且支持磁吸快拆。',
    minExplode: 0.55,
  },
  tank: {
    label: '亚克力缸体 · 透明方舱',
    desc: '高透亚克力一体折弯方舱，留出四周微倒角与底部插槽公差。',
    minExplode: 0.55,
  },
  display: {
    label: 'IPS 彩屏 · 像素水族箱',
    desc: '正方形 IPS 高刷彩屏贴合前框，实时渲染像素鱼群、水草与爱心气泡。',
    minExplode: 0.65,
  },
  pcb: {
    label: 'ESP32 主板 · 核心控板',
    desc: '集成 ESP32 无线模组、IMU 敲击传感器与 USB-C 供电调试口，免飞线直插。',
    minExplode: 0.72,
  },
  base: {
    label: '3D 打印底座 · 参数化外壳',
    desc: '哑光奶白 PLA/PETG 一体底座，预留正面散热/声学开口、4 颗螺丝柱与防滑脚垫。',
    minExplode: 0.5,
  },
};

if (!stage || !canvas) {
  throw new Error('CAD stage elements missing');
}

function createAquariumCanvasTexture() {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.NearestFilter;

  const fish = [
    { x: 64, y: 120, vx: 22, col: '#FF7D3B', fin: '#FFE0B5', dir: 1, s: 1.0 },
    { x: 185, y: 152, vx: -18, col: '#2CC7D6', fin: '#B8F3F7', dir: -1, s: 0.9 },
    { x: 126, y: 170, vx: 15, col: '#F6C244', fin: '#FFF0B8', dir: 1, s: 0.78 },
  ];
  const hearts = [
    { x: 112, y: 140, vy: 20, phase: 0 },
    { x: 146, y: 162, vy: 17, phase: 2.1 },
    { x: 96, y: 172, vy: 15, phase: 4.0 },
  ];

  function drawHeart(x, y, size, color) {
    ctx.fillStyle = color;
    ctx.fillRect(x - size, y - size, size, size);
    ctx.fillRect(x + size * 0.2, y - size, size, size);
    ctx.fillRect(x - size * 1.4, y - size * 0.2, size * 2.8, size * 1.1);
    ctx.fillRect(x - size * 0.9, y + size * 0.9, size * 1.8, size * 0.9);
    ctx.fillRect(x - size * 0.35, y + size * 1.7, size * 0.7, size * 0.6);
  }

  function update(t, dt) {
    // Background dark IPS glass
    const bg = ctx.createLinearGradient(0, 0, 0, 256);
    bg.addColorStop(0, '#0D131A');
    bg.addColorStop(0.68, '#101B26');
    bg.addColorStop(1, '#1B1A16');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 256, 256);

    // Animated water surface line
    ctx.strokeStyle = '#53C7F0';
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let x = 0; x <= 256; x += 8) {
      const y = 38 + Math.sin(x * 0.045 + t * 2.4) * 3.2;
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Sand seabed
    ctx.fillStyle = '#9C7E52';
    ctx.fillRect(0, 204, 256, 52);
    ctx.fillStyle = '#B59462';
    ctx.fillRect(0, 200, 256, 6);

    // Seaweed
    ctx.fillStyle = '#4B9B64';
    [22, 34, 214, 228].forEach((sx, i) => {
      for (let seg = 0; seg < 6; seg++) {
        const sway = Math.sin(t * 2.2 + seg * 0.6 + i) * 3;
        ctx.fillRect(sx + sway, 194 - seg * 9, 6, 8);
      }
    });

    // Little coral & SpongeBob-inspired cute block/star silhouettes
    ctx.fillStyle = '#E8C547';
    ctx.fillRect(72, 184, 14, 16);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(74, 187, 3, 3);
    ctx.fillRect(80, 187, 3, 3);

    ctx.fillStyle = '#EB87A2';
    ctx.fillRect(160, 186, 12, 14);
    ctx.fillRect(163, 182, 6, 4);

    // Jellyfish
    const jy = 78 + Math.sin(t * 1.9) * 8;
    const jx = 128 + Math.cos(t * 0.8) * 14;
    ctx.fillStyle = '#3B82F6';
    ctx.fillRect(jx - 11, jy - 8, 22, 12);
    ctx.fillStyle = '#93C5FD';
    ctx.fillRect(jx - 7, jy - 11, 14, 4);
    ctx.fillStyle = '#60A5FA';
    ctx.fillRect(jx - 7, jy + 5, 2, 10);
    ctx.fillRect(jx - 1, jy + 5, 2, 12);
    ctx.fillRect(jx + 5, jy + 5, 2, 9);

    // Swimming pixel fish
    fish.forEach((f) => {
      f.x += f.vx * dt;
      if (f.x > 224) {
        f.x = 224;
        f.vx = -Math.abs(f.vx);
        f.dir = -1;
      } else if (f.x < 32) {
        f.x = 32;
        f.vx = Math.abs(f.vx);
        f.dir = 1;
      }
      const fy = f.y + Math.sin(t * 3 + f.s * 4) * 5;
      ctx.save();
      ctx.translate(f.x, fy);
      ctx.scale(f.dir * f.s, f.s);
      ctx.fillStyle = f.col;
      ctx.fillRect(-10, -6, 20, 12);
      ctx.fillRect(-6, -9, 12, 3);
      ctx.fillRect(-6, 6, 12, 3);
      ctx.fillStyle = f.fin;
      ctx.fillRect(-16, -5, 6, 10);
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(4, -3, 4, 4);
      ctx.fillStyle = '#111827';
      ctx.fillRect(6, -2, 2, 2);
      ctx.restore();
    });

    // Rising pixel hearts
    hearts.forEach((h) => {
      const progress = ((t * 0.42 + h.phase) % 1);
      const hx = h.x + Math.sin(t * 3 + h.phase) * 6;
      const hy = 178 - progress * 82;
      ctx.globalAlpha = 1 - Math.abs(progress * 2 - 1) * 0.7;
      drawHeart(hx, hy, 4, '#F472B6');
    });
    ctx.globalAlpha = 1;

    // Subtle tiny white bubbles
    ctx.fillStyle = 'rgba(186, 230, 253, 0.55)';
    for (let i = 0; i < 6; i++) {
      const bx = 46 + i * 33;
      const by = 190 - ((t * 24 + i * 38) % 148);
      ctx.fillRect(bx, by, 3, 3);
    }

    tex.needsUpdate = true;
  }

  update(0, 0.016);
  return { texture: tex, update };
}

function roundedRectShape(w, h, r) {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

function createRoundedBoxGeometry(w, h, d, r = 0.14, bevel = 0.03) {
  const shape = roundedRectShape(w, h, r);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth: d,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: bevel,
    bevelThickness: bevel,
  });
  geo.center();
  return geo;
}

function initViewer() {
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
  } catch (err) {
    if (fallback) fallback.hidden = false;
    canvas.hidden = true;
    return;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = envRT.texture;
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(32, 16 / 11, 0.1, 100);
  const DEFAULT_CAM_POS = new THREE.Vector3(6.8, 4.95, 7.8);
  const DEFAULT_TARGET = new THREE.Vector3(0, 0.15, 0);
  camera.position.copy(DEFAULT_CAM_POS);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(DEFAULT_TARGET);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.enableZoom = false; // Do not hijack page scroll
  controls.enablePan = false;
  controls.minPolarAngle = 0.28;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.75;
  controls.update();

  controls.addEventListener('start', () => {
    controls.autoRotate = false;
  });

  // Soft studio lighting
  const hemi = new THREE.HemisphereLight('#FFFDF9', '#DDD5C8', 0.9);
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight('#FFF7EB', 1.6);
  keyLight.position.set(5, 9, 6);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.radius = 4;
  keyLight.shadow.camera.near = 1;
  keyLight.shadow.camera.far = 25;
  const d = 5;
  keyLight.shadow.camera.left = -d;
  keyLight.shadow.camera.right = d;
  keyLight.shadow.camera.top = d;
  keyLight.shadow.camera.bottom = -d;
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight('#DCEBF7', 0.85);
  rimLight.position.set(-6, 4, -5);
  scene.add(rimLight);

  // Subtle floor shadow catcher
  const shadowFloor = new THREE.Mesh(
    new THREE.PlaneGeometry(18, 18),
    new THREE.ShadowMaterial({ opacity: 0.14 })
  );
  shadowFloor.rotation.x = -Math.PI / 2;
  shadowFloor.position.y = -1.55;
  shadowFloor.receiveShadow = true;
  scene.add(shadowFloor);

  // Root assembly
  const root = new THREE.Group();
  root.position.y = 0.1;
  scene.add(root);

  const layerGroups = {
    lid: new THREE.Group(),
    tank: new THREE.Group(),
    display: new THREE.Group(),
    pcb: new THREE.Group(),
    base: new THREE.Group(),
    fasteners: new THREE.Group(),
  };
  Object.values(layerGroups).forEach((g) => root.add(g));

  const layerMaterials = {
    lid: [],
    tank: [],
    display: [],
    pcb: [],
    base: [],
  };

  function trackMat(key, mat) {
    layerMaterials[key].push({
      mat,
      baseEmissive: mat.emissive ? mat.emissive.clone() : new THREE.Color(0x000000),
      baseIntensity: mat.emissiveIntensity || 0,
    });
    return mat;
  }

  // --- Layer 1: Lid (frosted matte-white top diffuser cap) ---
  const lidMat = trackMat(
    'lid',
    new THREE.MeshPhysicalMaterial({
      color: '#F5F2EC',
      roughness: 0.34,
      metalness: 0.02,
      transmission: 0.22,
      thickness: 0.2,
      emissive: '#B85D34',
      emissiveIntensity: 0,
    })
  );
  const lidPlate = new THREE.Mesh(createRoundedBoxGeometry(2.14, 0.12, 2.14, 0.16, 0.025), lidMat);
  lidPlate.castShadow = true;
  lidPlate.receiveShadow = true;
  layerGroups.lid.add(lidPlate);
  const lidLip = new THREE.Mesh(
    createRoundedBoxGeometry(1.94, 0.1, 1.94, 0.1, 0.01),
    trackMat(
      'lid',
      new THREE.MeshStandardMaterial({
        color: '#E9E4DC',
        roughness: 0.55,
        metalness: 0.04,
        emissive: '#B85D34',
        emissiveIntensity: 0,
      })
    )
  );
  lidLip.position.y = -0.1;
  layerGroups.lid.add(lidLip);

  // --- Layer 2: Crystal-clear acrylic cube shell ---
  const tankGeo = createRoundedBoxGeometry(2.06, 1.96, 1.88, 0.12, 0.018);
  const tankMat = trackMat(
    'tank',
    new THREE.MeshPhysicalMaterial({
      color: '#EEF6FA',
      roughness: 0.08,
      metalness: 0.0,
      transparent: true,
      opacity: 0.36,
      transmission: 0.65,
      ior: 1.49,
      thickness: 0.18,
      depthWrite: false,
      emissive: '#38BDF8',
      emissiveIntensity: 0,
    })
  );
  const tankMesh = new THREE.Mesh(tankGeo, tankMat);
  tankMesh.castShadow = true;
  layerGroups.tank.add(tankMesh);

  const edgeLines = new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(2.08, 1.98, 1.9)),
    new THREE.LineBasicMaterial({ color: '#8A96A3', transparent: true, opacity: 0.45 })
  );
  layerGroups.tank.add(edgeLines);

  // --- Layer 3: IPS LCD Panel with live animated CanvasTexture ---
  const bezelMat = trackMat(
    'display',
    new THREE.MeshStandardMaterial({
      color: '#191C21',
      roughness: 0.28,
      metalness: 0.25,
      emissive: '#B85D34',
      emissiveIntensity: 0,
    })
  );
  const bezel = new THREE.Mesh(createRoundedBoxGeometry(1.76, 1.72, 0.09, 0.08, 0.015), bezelMat);
  bezel.castShadow = true;
  layerGroups.display.add(bezel);

  const aqua = createAquariumCanvasTexture();
  const screenMat = new THREE.MeshBasicMaterial({ map: aqua.texture });
  const screenMesh = new THREE.Mesh(new THREE.PlaneGeometry(1.56, 1.56), screenMat);
  screenMesh.position.z = 0.064;
  layerGroups.display.add(screenMesh);

  // Thin aluminum display ribbon frame backplate
  const backFrame = new THREE.Mesh(
    new THREE.BoxGeometry(1.54, 1.52, 0.03),
    new THREE.MeshStandardMaterial({ color: '#B7BFC7', roughness: 0.35, metalness: 0.78 })
  );
  backFrame.position.z = -0.062;
  layerGroups.display.add(backFrame);

  // --- Layer 4: ESP32-Mosaico PCB ---
  const pcbMat = trackMat(
    'pcb',
    new THREE.MeshStandardMaterial({
      color: '#1E272E',
      roughness: 0.42,
      metalness: 0.22,
      emissive: '#B85D34',
      emissiveIntensity: 0,
    })
  );
  const pcbBoard = new THREE.Mesh(createRoundedBoxGeometry(1.86, 0.07, 1.52, 0.08, 0.008), pcbMat);
  pcbBoard.castShadow = true;
  pcbBoard.receiveShadow = true;
  layerGroups.pcb.add(pcbBoard);

  // Brushed aluminum ESP32 RF shield
  const rfShield = new THREE.Mesh(
    new THREE.BoxGeometry(0.62, 0.14, 0.56),
    new THREE.MeshStandardMaterial({ color: '#CBD2D9', roughness: 0.26, metalness: 0.88 })
  );
  rfShield.position.set(-0.28, 0.1, -0.06);
  rfShield.castShadow = true;
  layerGroups.pcb.add(rfShield);

  // Gold IMU sensor IC
  const imuChip = new THREE.Mesh(
    new THREE.BoxGeometry(0.24, 0.06, 0.24),
    new THREE.MeshStandardMaterial({ color: '#D4A857', roughness: 0.3, metalness: 0.85 })
  );
  imuChip.position.set(0.46, 0.06, 0.22);
  layerGroups.pcb.add(imuChip);

  // USB-C port
  const usbPort = new THREE.Mesh(
    new THREE.BoxGeometry(0.32, 0.12, 0.26),
    new THREE.MeshStandardMaterial({ color: '#A8B1BA', roughness: 0.25, metalness: 0.9 })
  );
  usbPort.position.set(0, 0.07, 0.68);
  layerGroups.pcb.add(usbPort);

  // Gold pin header pads along left and right edges
  const pinMat = new THREE.MeshStandardMaterial({ color: '#E0B85C', roughness: 0.28, metalness: 0.9 });
  const pinGeo = new THREE.BoxGeometry(0.08, 0.04, 0.08);
  for (let i = 0; i < 8; i++) {
    const z = -0.56 + i * 0.16;
    const pL = new THREE.Mesh(pinGeo, pinMat);
    pL.position.set(-0.82, 0.045, z);
    const pR = new THREE.Mesh(pinGeo, pinMat);
    pR.position.set(0.82, 0.045, z);
    layerGroups.pcb.add(pL, pR);
  }

  // Tiny glowing amber power LED on PCB
  const pwrLed = new THREE.Mesh(
    new THREE.BoxGeometry(0.08, 0.05, 0.08),
    new THREE.MeshBasicMaterial({ color: '#38D9A9' })
  );
  pwrLed.position.set(0.55, 0.06, -0.45);
  layerGroups.pcb.add(pwrLed);

  // --- Layer 5: Matte-ivory 3D-printed chamfered base enclosure ---
  const baseMat = trackMat(
    'base',
    new THREE.MeshStandardMaterial({
      color: '#EAE5DC',
      roughness: 0.62,
      metalness: 0.03,
      emissive: '#B85D34',
      emissiveIntensity: 0,
    })
  );
  const baseBody = new THREE.Mesh(createRoundedBoxGeometry(2.38, 0.68, 2.24, 0.2, 0.05), baseMat);
  baseBody.castShadow = true;
  baseBody.receiveShadow = true;
  layerGroups.base.add(baseBody);

  // Recessed inner cradle dark trim
  const cradleTrim = new THREE.Mesh(
    createRoundedBoxGeometry(2.04, 0.12, 1.9, 0.1, 0.01),
    new THREE.MeshStandardMaterial({ color: '#30343A', roughness: 0.55, metalness: 0.15 })
  );
  cradleTrim.position.y = 0.36;
  layerGroups.base.add(cradleTrim);

  // Front pill-shaped speaker/USB slot
  const slotMat = new THREE.MeshStandardMaterial({ color: '#262321', roughness: 0.85, metalness: 0.1 });
  const frontSlot = new THREE.Mesh(createRoundedBoxGeometry(0.68, 0.16, 0.08, 0.08, 0.005), slotMat);
  frontSlot.position.set(0, 0.02, 1.15);
  layerGroups.base.add(frontSlot);

  // 4 corner rubberized feet
  const footMat = new THREE.MeshStandardMaterial({ color: '#8F8A82', roughness: 0.85, metalness: 0.02 });
  const footGeo = new THREE.CylinderGeometry(0.18, 0.16, 0.16, 20);
  [
    [-0.86, -0.44, -0.78],
    [0.86, -0.44, -0.78],
    [-0.86, -0.44, 0.78],
    [0.86, -0.44, 0.78],
  ].forEach(([fx, fy, fz]) => {
    const foot = new THREE.Mesh(footGeo, footMat);
    foot.position.set(fx, fy, fz);
    foot.castShadow = true;
    layerGroups.base.add(foot);
  });

  // --- Layer 6: 4 metallic M2 screws ---
  const screwMat = new THREE.MeshStandardMaterial({ color: '#B4BCC4', roughness: 0.25, metalness: 0.92 });
  const screws = [];
  const screwOffsets = [
    [-0.92, -0.74],
    [0.92, -0.74],
    [-0.92, 0.74],
    [0.92, 0.74],
  ];
  screwOffsets.forEach(([sx, sz]) => {
    const g = new THREE.Group();
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.045, 16), screwMat);
    const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.22, 12), screwMat);
    shaft.position.y = -0.11;
    g.add(head, shaft);
    g.userData.baseX = sx;
    g.userData.baseZ = sz;
    layerGroups.fasteners.add(g);
    screws.push(g);
  });

  // Assembled baseline & exploded offsets
  const POSITIONS = {
    lid: { rest: [0, 1.48, 0], exp: [0, 2.38, 0] },
    tank: { rest: [0, 0.44, 0], exp: [0, 1.05, 0] },
    display: { rest: [0, 0.44, 0.62], exp: [0, 0.92, 1.82] },
    pcb: { rest: [0, -0.32, 0], exp: [0, -0.38, 0] },
    base: { rest: [0, -0.66, 0], exp: [0, -1.16, 0] },
  };

  let targetExplode = 0.68;
  let currentExplode = 0.68;
  let activeLayer = null;

  function applyExplode(e) {
    Object.keys(POSITIONS).forEach((key) => {
      const p = POSITIONS[key];
      layerGroups[key].position.set(
        THREE.MathUtils.lerp(p.rest[0], p.exp[0], e),
        THREE.MathUtils.lerp(p.rest[1], p.exp[1], e),
        THREE.MathUtils.lerp(p.rest[2], p.exp[2], e)
      );
    });
    screws.forEach((sc) => {
      const spread = 1 + e * 0.24;
      sc.position.set(
        sc.userData.baseX * spread,
        THREE.MathUtils.lerp(-0.18, -0.92, e),
        sc.userData.baseZ * spread
      );
    });
    shadowFloor.position.y = THREE.MathUtils.lerp(-1.26, -1.96, e);
  }

  function syncUiExplode(val) {
    const pct = Math.round(val * 100);
    if (slider) slider.value = String(pct);
    if (percentEl) percentEl.textContent = `${pct}%`;
  }

  function setActiveLayer(layerKey) {
    activeLayer = activeLayer === layerKey ? null : layerKey;
    layerBtns.forEach((b) => {
      const on = b.getAttribute('data-layer') === activeLayer;
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', String(on));
    });
    if (activeLayer && LAYER_META[activeLayer]) {
      const meta = LAYER_META[activeLayer];
      if (layerNote) layerNote.textContent = `${meta.label}：${meta.desc}`;
      if (targetExplode < meta.minExplode) {
        targetExplode = meta.minExplode;
        syncUiExplode(targetExplode);
      }
    } else if (layerNote) {
      layerNote.textContent = '点击任意部件标签，查看赛博鱼缸的分层结构与打印设计。';
    }
  }

  slider?.addEventListener('input', () => {
    const v = Number(slider.value) / 100;
    targetExplode = THREE.MathUtils.clamp(v, 0, 1);
    if (percentEl) percentEl.textContent = `${Math.round(targetExplode * 100)}%`;
  });

  btnExplode?.addEventListener('click', () => {
    targetExplode = 1;
    syncUiExplode(1);
  });

  btnAssemble?.addEventListener('click', () => {
    targetExplode = 0;
    syncUiExplode(0);
    setActiveLayer(null);
  });

  btnReset?.addEventListener('click', () => {
    camera.position.copy(DEFAULT_CAM_POS);
    controls.target.copy(DEFAULT_TARGET);
    controls.autoRotate = true;
    controls.update();
    targetExplode = 0.68;
    syncUiExplode(0.68);
    setActiveLayer(null);
  });

  layerBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.getAttribute('data-layer');
      if (key && LAYER_META[key]) setActiveLayer(key);
    });
  });

  function resize() {
    const rect = stage.getBoundingClientRect();
    const w = Math.max(240, Math.round(rect.width));
    const h = Math.max(220, Math.round(rect.height));
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
  }

  resize();
  if ('ResizeObserver' in window) {
    new ResizeObserver(resize).observe(stage);
  } else {
    window.addEventListener('resize', resize);
  }

  applyExplode(currentExplode);
  syncUiExplode(currentExplode);

  // Pause rendering when scrolled offscreen
  let isVisible = true;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(
      (entries) => {
        isVisible = entries[0]?.isIntersecting ?? true;
      },
      { threshold: 0.02 }
    ).observe(stage);
  }

  const clock = new THREE.Clock();
  let elapsed = 0;

  // Render first frame synchronously so Playwright/initial load is crisp immediately
  renderer.render(scene, camera);

  function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(clock.getDelta(), 0.05);
    if (!isVisible) return;

    elapsed += dt;
    aqua.update(elapsed, dt);

    currentExplode = THREE.MathUtils.lerp(currentExplode, targetExplode, 0.12);
    applyExplode(currentExplode);

    // Highlight selected layer subtly
    Object.keys(layerMaterials).forEach((key) => {
      const isSelected = activeLayer === key;
      const pulse = isSelected ? 0.16 + Math.sin(elapsed * 4.5) * 0.07 : 0;
      layerMaterials[key].forEach(({ mat, baseIntensity }) => {
        if ('emissiveIntensity' in mat) {
          mat.emissiveIntensity = THREE.MathUtils.lerp(
            mat.emissiveIntensity,
            isSelected ? pulse : baseIntensity,
            0.14
          );
        }
      });
    });

    controls.update();
    renderer.render(scene, camera);
  }

  animate();
}

initViewer();
