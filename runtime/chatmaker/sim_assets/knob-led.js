(() => {
  const config = ChatSimDimmer;
  const viewport = document.querySelector(".viewport");
  const schematic = document.querySelector(".schematic");
  const context = document.querySelector("#wires").getContext("2d");
  const slider = document.querySelector("#level");
  const output = document.querySelector("#status");
  const board = document.querySelector("#board");
  const pot = document.querySelector("#pot");
  const lamp = document.querySelector("#lamp");
  const resistor = document.querySelector("#resistor");
  const faultSelect = document.querySelector("#fault-select");
  const faultNote = document.querySelector("#fault-note");
  const boundaryEl = document.querySelector("[data-chatsim-boundary]");
  const firmware = Uint8Array.from(atob(document.querySelector("#program").textContent), char => char.charCodeAt(0));
  const pins = config.pins;
  const esp = config.mode === "program-logic";
  const boardFamily = esp ? "esp32" : "uno-r3";
  let activeFault = "normal";
  let lastDuty = 0;

  const FAULT_CATALOG = [
    {
      id: "normal",
      label: "正常接线（对照基准）",
      cause: "当前为正常接线。切到常见错线可观察真实因果故障。",
      hazardous: false,
    },
    {
      id: "floating-gnd",
      label: "漏接公共 GND（参考地悬空）",
      cause: "故障现象：旋钮失效且 LED 不亮——原因：漏接公共 GND，电位器分压缺少参考地，LED 回路无法回流。",
      hazardous: false,
    },
    {
      id: "missing-resistor",
      label: "漏串 330 Ω 限流电阻（过流风险）",
      cause: "危险故障：漏接 330 Ω 限流电阻！IO 引脚直推 LED 会引起过流烧坏灯珠或 IO 口，仿真已触发保护阻断。",
      hazardous: true,
    },
    esp ? {
      id: "adc-5v-overvoltage",
      label: "旋钮供电误接 VIN/5V（灌入 3.3V GPIO34）",
      cause: "危险故障：ESP32 GPIO 耐压仅 3.3V！旋钮接 5V 在拧过约 66% 后会向 GPIO34 灌入超压信号，导致读数饱和失真且有击穿风险。",
      hazardous: true,
    } : {
      id: "wrong-pwm-pin",
      label: "LED 误接普通脚 D4（代码输出 PWM D3）",
      cause: "故障现象：拧旋钮 LED 始终不亮——原因：程序从带 ~ 的 PWM 脚 D3 输出调光脉冲，但 LED 误接在 D4。",
      hazardous: false,
    },
  ];
  const wires = [
    [board, pins.supply, pot, "VCC", config.supply + " → 旋钮一侧", "#c1543c"],
    [board, pins.ground, pot, "GND", "GND → 旋钮另一侧", "#374b54"],
    [board, pins.input, pot, "SIG", config.input + " → 旋钮中间脚", "#2a7d66"],
    [board, pins.output, resistor, "1", config.output + " → 330 Ω 电阻", "#235f97"],
    [resistor, "2", lamp, "A", "电阻另一端 → LED 长脚（+）", "#a47419"],
    [lamp, "C", board, pins.ground, "LED 短脚（−）→ GND", "#374b54"],
  ];

  function wireDiagram() {
    const scale = viewport.clientWidth / 580;
    schematic.style.setProperty("--scale", String(scale));
    context.setTransform(2, 0, 0, 2, 0, 0);
    context.clearRect(0, 0, 580, 322);
    const origin = schematic.getBoundingClientRect();
    function endpoint(part, name) {
      const pin = part.pinInfo.find(entry => entry.name === name);
      const rect = part.getBoundingClientRect();
      return { x: (rect.left - origin.left) / scale + pin.x, y: (rect.top - origin.top) / scale + pin.y };
    }
    const esp = config.mode === "program-logic";
    const path = [
      (a, b) => esp ? [[a.x + 33, a.y], [a.x + 33, 213], [b.x, 213]]
        : [[a.x, 251], [b.x, 251]],
      (a, b) => esp ? [[a.x + 16, a.y], [a.x + 16, 286], [b.x, 286]]
        : [[a.x, 286], [b.x, 286]],
      (a, b) => esp ? [[a.x - 41, a.y], [a.x - 41, 304], [b.x, 304]]
        : [[a.x, 269], [b.x, 269]],
      (a, b) => [...(esp ? [[a.x + 23, a.y]] : []), [a.x + (esp ? 23 : 0), 31],
        [b.x - 15, 31], [b.x - 15, b.y]],
      (a, b) => [[b.x + 27, a.y], [b.x + 27, b.y + 17], [b.x, b.y + 17]],
      (a, b) => [[a.x, 221], [555, 221], [555, 297], [b.x + (esp ? 16 : 0), 297],
        ...(esp ? [[b.x + 16, b.y]] : [])],
    ];
    for (const [index, [part, pin, device, terminal, , color]] of wires.entries()) {
      const a = endpoint(part, pin);
      const b = endpoint(device, terminal);
      const isGroundFault = activeFault === "floating-gnd" && terminal === "GND";
      const isResFault = activeFault === "missing-resistor" && (part === resistor || device === resistor);
      const isPinFault = (activeFault === "wrong-pwm-pin" && part === board && pin === pins.output)
        || (activeFault === "adc-5v-overvoltage" && part === board && pin === pins.supply);
      const broken = isGroundFault || isResFault || isPinFault;
      context.save();
      context.beginPath();
      context.moveTo(a.x, a.y);
      for (const [x, y] of path[index](a, b)) context.lineTo(x, y);
      context.lineTo(b.x, b.y);
      context.lineJoin = "round";
      context.strokeStyle = "#fff";
      context.lineWidth = 6;
      context.stroke();
      context.strokeStyle = broken ? "#c0392b" : color;
      context.lineWidth = 3.2;
      if (broken) context.setLineDash([6, 5]);
      context.stroke();
      context.restore();
      for (const { x, y } of [a, b]) {
        context.beginPath();
        context.arc(x, y, 4, 0, 2 * Math.PI);
        context.fillStyle = broken ? "#c0392b" : color;
        context.fill();
      }
    }
  }

  function currentFaultMeta() {
    return FAULT_CATALOG.find((item) => item.id === activeFault) || FAULT_CATALOG[0];
  }

  function showDuty(duty) {
    lastDuty = duty;
    const meta = currentFaultMeta();
    const hasFault = meta.id !== "normal";
    let effectiveDuty = duty;
    if (activeFault === "floating-gnd" || activeFault === "missing-resistor" || activeFault === "wrong-pwm-pin") {
      effectiveDuty = 0;
    } else if (activeFault === "adc-5v-overvoltage") {
      const sliderVal = Number(slider.value);
      const saturated = sliderVal > 66;
      effectiveDuty = saturated ? 1 : duty;
    }
    const percent = Math.round(effectiveDuty * 100);
    lamp.value = percent > 0;
    lamp.brightness = effectiveDuty;
    output.dataset.fault = hasFault ? "active" : "normal";
    if (hasFault) {
      output.dataset.level = "fault:" + meta.id + ":" + percent;
      output.textContent = meta.cause + "（当前 LED 亮度 " + percent + "%）";
    } else if (output.dataset.level !== String(percent)) {
      output.dataset.level = String(percent);
      output.textContent = "LED 亮度 " + percent + "%";
    }
  }

  function setFault(faultId) {
    const valid = FAULT_CATALOG.some((item) => item.id === faultId);
    activeFault = valid ? faultId : "normal";
    const meta = currentFaultMeta();
    if (faultSelect) faultSelect.value = meta.id;
    if (faultNote) {
      faultNote.textContent = meta.cause;
      faultNote.dataset.fault = meta.id === "normal" ? "normal" : "active";
    }
    if (pot.isConnected) wireDiagram();
    showDuty(lastDuty);
    return meta;
  }

  function startAvr() {
    const { CPU, avrInstruction, AVRIOPort, portBConfig, portCConfig, portDConfig,
      AVRTimer, timer0Config, timer1Config, timer2Config, AVRUSART, usart0Config, AVRADC, adcConfig } = ChatSimAVR;
    const words = new Uint16Array(16 * 1024).fill(65535);
    for (let offset = 0; offset < firmware.length; offset += 2) {
      words[offset / 2] = firmware[offset] | ((firmware[offset + 1] ?? 255) << 8);
    }
    const cpu = new CPU(words, 2048);
    new AVRIOPort(cpu, portBConfig);
    new AVRIOPort(cpu, portCConfig);
    const port = new AVRIOPort(cpu, portDConfig);
    new AVRTimer(cpu, timer0Config);
    new AVRTimer(cpu, timer1Config);
    new AVRTimer(cpu, timer2Config);
    new AVRUSART(cpu, usart0Config, 16_000_000);
    const adc = new AVRADC(cpu, adcConfig);
    let high = false;
    let highCycles = 0;
    let lastCycle = cpu.cycles;
    port.addListener(value => {
      if (high) highCycles += cpu.cycles - lastCycle;
      high = Boolean(value & (1 << 3));
      lastCycle = cpu.cycles;
    });
    function frame() {
      adc.channelValues[0] = Number(slider.value) / 100 * 5;
      const start = lastCycle = cpu.cycles;
      const end = start + 16 * 16000;
      highCycles = 0;
      while (cpu.cycles < end) {
        avrInstruction(cpu);
        cpu.tick();
      }
      if (high) highCycles += cpu.cycles - lastCycle;
      showDuty(highCycles / (cpu.cycles - start));
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  async function ready() {
    for (const [, , , , label, color] of wires) {
      const item = document.createElement("li");
      item.textContent = label;
      item.style.setProperty("--wire", color);
      document.querySelector("aside ul").append(item);
    }
    await Promise.all([board.updateComplete, pot.updateComplete, resistor.updateComplete, lamp.updateComplete]);
    wireDiagram();
    new ResizeObserver(wireDiagram).observe(viewport);
    board.ledPower = true;
    pot.max = 100;
    slider.addEventListener("input", () => { pot.value = Number(slider.value); });
    pot.addEventListener("input", event => {
      if (event.target !== pot || typeof event.detail !== "number") return;
      slider.value = pot.value;
      slider.dispatchEvent(new Event("input"));
    });
    if (config.mode === "firmware") {
      startAvr();
    } else {
      const { instance } = await WebAssembly.instantiate(firmware);
      instance.exports._initialize?.();
      const update = () => showDuty(instance.exports.knob_pwm(Math.round(Number(slider.value) * 4095 / 100)) / 255);
      slider.addEventListener("input", update);
      update();
    }
    for (const item of FAULT_CATALOG.slice(1)) {
      const opt = document.createElement("option");
      opt.value = item.id;
      opt.textContent = item.label;
      faultSelect?.append(opt);
    }
    faultSelect?.addEventListener("change", () => setFault(faultSelect.value));
    window.__CHATSIM_DIAG__ = {
      boardFamily,
      getFault: () => activeFault,
      setFault,
      listFaults: () => FAULT_CATALOG.slice(),
      boundaryNote: boundaryEl?.textContent || "",
      diagnose: () => {
        const meta = currentFaultMeta();
        return {
          boardFamily,
          fault: meta.id,
          active: meta.id !== "normal",
          cause: meta.cause,
          hazardous: Boolean(meta.hazardous),
          boundaryNote: boundaryEl?.textContent || "",
        };
      },
    };
    slider.disabled = false;
  }
  ready().catch(() => { output.textContent = "实验未加载，请重新生成预览。"; });
})();
