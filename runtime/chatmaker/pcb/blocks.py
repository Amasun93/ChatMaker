"""Pre-verified circuit building blocks, LCSC catalog, and Gate 0 board planner."""

from __future__ import annotations

from typing import Any


JLC_FREE_MAX_WIDTH_MM = 100.0
JLC_FREE_MAX_HEIGHT_MM = 100.0
EXTENDED_FEEDER_FEE_CNY = 15.0
AMS1117_SAFE_CONTINUOUS_MA = 500
AMS1117_MAX_MA = 800

ESP32_S3_FORBIDDEN_GPIOS = {
    26: "SPI Flash 内部占用",
    27: "SPI Flash 内部占用",
    28: "SPI Flash 内部占用",
    29: "SPI Flash 内部占用",
    30: "SPI Flash 内部占用",
    31: "SPI Flash 内部占用",
    32: "SPI Flash 内部占用",
    35: "Octal PSRAM 内部占用",
    36: "Octal PSRAM 内部占用",
    37: "Octal PSRAM 内部占用",
}
ESP32_S3_CAUTION_GPIOS = {
    0: "BOOT0 Strapping 脚（上电低电平进入下载模式，外接开关需防误拉低）",
    3: "JTAG/Strapping 脚，避免接强下拉负载",
    19: "原生 USB D-，如用 USB 烧录或串口则勿挪作他用",
    20: "原生 USB D+，如用 USB 烧录或串口则勿挪作他用",
    45: "VSPI Strapping 脚（影响 Flash 供电电压），严禁默认接上拉/下拉",
    46: "Strapping 脚且仅支持输入，严禁默认接高电平负载",
}

LCSC_PARTS_CATALOG: tuple[dict[str, Any], ...] = (
    {
        "lcsc": "C456012",
        "name": "TYPE-C 6P",
        "category": "USB-C 供电接口",
        "footprint": "TYPE-C-SMD_TYPE-C-6P_1",
        "library_class": "Extended",
        "solderability": "easy",
        "unit_price_cny_est": 0.35,
        "note": "纯 5V 供电首选：焊盘宽大易手焊、无悬空高速脚、无槽孔间距冲突",
    },
    {
        "lcsc": "C2988369",
        "name": "GT-USB-7010ASV",
        "category": "USB-C 16P 通信+供电接口",
        "footprint": "USB-C-SMD_GT-USB-7010ASV",
        "library_class": "Extended",
        "solderability": "medium",
        "unit_price_cny_est": 0.55,
        "note": "需 USB2.0 D+/D- 烧录通信时选用，焊盘脚位唯一无重复",
    },
    {
        "lcsc": "C6186",
        "name": "AMS1117-3.3",
        "category": "3.3V LDO 稳压芯片",
        "footprint": "SOT-223",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.25,
        "note": "5V 转 3.3V（标称 800mA，建议持续 ≤500mA）；2 脚与 4 脚(TAB)均为 VOUT",
    },
    {
        "lcsc": "C23186",
        "name": "0603WAF5101T5E",
        "category": "电阻 5.1kΩ 0603",
        "footprint": "R0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.01,
        "note": "Type-C CC1/CC2 必配下拉电阻，防止双头 Type-C 线不出电",
    },
    {
        "lcsc": "C23162",
        "name": "0603WAF4701T5E",
        "category": "电阻 4.7kΩ 0603",
        "footprint": "R0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.01,
        "note": "I2C SDA/SCL 总线上拉电阻",
    },
    {
        "lcsc": "C25804",
        "name": "0603WAF1002T5E",
        "category": "电阻 10kΩ 0603",
        "footprint": "R0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.01,
        "note": "MCU EN/按键上拉常用电阻",
    },
    {
        "lcsc": "C21190",
        "name": "0603WAF1001T5E",
        "category": "电阻 1kΩ 0603",
        "footprint": "R0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.01,
        "note": "LED 指示灯限流电阻",
    },
    {
        "lcsc": "C19702",
        "name": "CL10A106KP8NNNC",
        "category": "电容 10uF 0603",
        "footprint": "C0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.04,
        "note": "LDO 输入/输出储能滤波电容",
    },
    {
        "lcsc": "C14663",
        "name": "CC0603KRX7R9BB104",
        "category": "电容 100nF 0603",
        "footprint": "C0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.02,
        "note": "芯片电源脚高频去耦电容（贴脚放置）",
    },
    {
        "lcsc": "C45783",
        "name": "CL21A226MAQNNNE",
        "category": "电容 22uF 0805",
        "footprint": "C0805",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.08,
        "note": "ESP32 与舵机 5V 电源局部储能电容",
    },
    {
        "lcsc": "C72043",
        "name": "19-217/GHC-YR1S2/3T",
        "category": "绿色 LED 0603",
        "footprint": "LED0603",
        "library_class": "Extended",
        "solderability": "easy",
        "unit_price_cny_est": 0.04,
        "note": "电源指示灯（注意实测引脚：2 脚为阳极 A、1 脚为阴极 K）",
    },
    {
        "lcsc": "C2286",
        "name": "KT-0603R",
        "category": "红色 LED 0603",
        "footprint": "LED0603",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.03,
        "note": "状态/测试指示灯，基础库（1 脚为阳极 A、2 脚为阴极 K）",
    },
    {
        "lcsc": "C318884",
        "name": "TS-1187A-B-A-B",
        "category": "轻触按键 4P SMD",
        "footprint": "SW-SMD_4P",
        "library_class": "Basic",
        "solderability": "easy",
        "unit_price_cny_est": 0.08,
        "note": "1-2 常通、3-4 常通，按下后 12 与 34 导通",
    },
    {
        "lcsc": "C124378",
        "name": "B-2100S04P-A110",
        "category": "直排针 1x4P 2.54mm",
        "footprint": "HDR-TH_4P-P2.54",
        "library_class": "Extended",
        "solderability": "easy",
        "unit_price_cny_est": 0.06,
        "note": "标准 2.54mm I2C/UART 传感器排针（可手焊或免贴片）",
    },
)

PARTS_BY_LCSC: dict[str, dict[str, Any]] = {item["lcsc"]: item for item in LCSC_PARTS_CATALOG}

VERIFIED_BLOCKS: tuple[dict[str, Any], ...] = (
    {
        "id": "BLK-PWR-USBC6",
        "name": "Type-C 5V 纯供电口",
        "category": "power",
        "classroom_friendly": True,
        "power_rail_out": "5V",
        "max_supply_ma": 2000,
        "typical_draw_ma": 0,
        "parts": [
            {"lcsc": "C456012", "qty": 1, "role": "6Pin Type-C 母座"},
            {"lcsc": "C23186", "qty": 2, "role": "CC1/CC2 5.1kΩ 下拉电阻"},
            {"lcsc": "C19702", "qty": 1, "role": "5V 输入储能电容 10uF"},
            {"lcsc": "C14663", "qty": 1, "role": "5V 输入去耦电容 100nF"},
        ],
        "rules": [
            "必配两颗独立 5.1kΩ 下拉电阻至 GND（切勿两脚短接共用一颗），确保双头 Type-C 线正常供电",
            "金属外壳 4 个固定焊盘接 GND，放置于板边且接口外缘与板边平齐或微突出",
            "5V 主干走线宽度 ≥ 25 mil",
        ],
    },
    {
        "id": "BLK-PWR-USBC16",
        "name": "Type-C 供电+USB2.0 通信口",
        "category": "power",
        "classroom_friendly": False,
        "power_rail_out": "5V",
        "max_supply_ma": 2000,
        "typical_draw_ma": 0,
        "parts": [
            {"lcsc": "C2988369", "qty": 1, "role": "16Pin USB2.0 Type-C 母座"},
            {"lcsc": "C23186", "qty": 2, "role": "CC1/CC2 5.1kΩ 下拉电阻"},
            {"lcsc": "C19702", "qty": 1, "role": "5V 输入储能电容 10uF"},
        ],
        "rules": [
            "D+/D- 差分线就近平行等长走线（长度差控制在 0.5mm 内）",
            "未使用的 SBU1/SBU2 引脚在原理图中明确标记为 NC",
        ],
    },
    {
        "id": "BLK-PWR-LDO33",
        "name": "5V 转 3.3V 经典稳压模块",
        "category": "power",
        "classroom_friendly": True,
        "power_rail_in": "5V",
        "power_rail_out": "3.3V",
        "max_supply_ma": 800,
        "safe_continuous_ma": 500,
        "typical_draw_ma": 5,
        "parts": [
            {"lcsc": "C6186", "qty": 1, "role": "AMS1117-3.3 稳压芯片"},
            {"lcsc": "C19702", "qty": 2, "role": "VIN / VOUT 10uF 滤波电容"},
            {"lcsc": "C14663", "qty": 2, "role": "VIN / VOUT 100nF 去耦电容"},
        ],
        "rules": [
            "AMS1117 2 脚和 4 脚(TAB)均连接 3V3，TAB 下方敷 3V3 散热铜皮",
            "3.3V 轨严禁直接带舵机、电机或大功率灯带；持续负载建议控制在 ≤ 500mA",
        ],
    },
    {
        "id": "BLK-MCU-ESP32S3",
        "name": "ESP32-S3-WROOM-1 最小系统",
        "category": "mcu",
        "classroom_friendly": False,
        "power_rail_in": "3.3V",
        "typical_draw_ma": 350,
        "parts": [
            {"lcsc": "C45783", "qty": 1, "role": "ESP32 3.3V 22uF 电源缓冲"},
            {"lcsc": "C14663", "qty": 2, "role": "芯片 VDD 100nF 贴脚去耦"},
            {"lcsc": "C25804", "qty": 1, "role": "EN 10kΩ 上拉电阻"},
            {"lcsc": "C318884", "qty": 2, "role": "BOOT / RST 轻触按键"},
        ],
        "rules": [
            "Wi-Fi 天线端伸出板边或全层铜箔挖空净空，下方严禁铺铜或走线",
            "严禁触碰 GPIO26-32（内部 Flash）与 GPIO35-37（Octal PSRAM）",
            "GPIO19/20 优先保留给原生 USB D-/D+；GPIO3/45/46 避免默认外接下拉负载",
        ],
    },
    {
        "id": "BLK-MCU-SOCKET",
        "name": "开发板插槽扩展底板（Nano/ESP32/星核板）",
        "category": "mcu",
        "classroom_friendly": True,
        "power_rail_in": "5V",
        "typical_draw_ma": 150,
        "parts": [
            {"lcsc": "C124378", "qty": 4, "role": "2.54mm 开发板母排座分段组合（可手焊）"},
        ],
        "rules": [
            "课堂首选方案：学生零贴片焊接主控芯片，直接插入现成开发板",
            "排针间距与板框定位孔必须与对应 ChatCAD 板卡轮廓完全一致",
        ],
    },
    {
        "id": "BLK-UI-LED",
        "name": "状态与电源指示灯",
        "category": "ui",
        "classroom_friendly": True,
        "power_rail_in": "3.3V",
        "typical_draw_ma": 5,
        "parts": [
            {"lcsc": "C2286", "qty": 1, "role": "红色 0603 LED（基础库）"},
            {"lcsc": "C21190", "qty": 1, "role": "1kΩ 限流电阻"},
        ],
        "rules": [
            "放置器件后必须通过引脚几何核对实际 A(阳极)/K(阴极) 极性，避免反接",
            "3.3V 下配 1kΩ 约 1.5mA 亮度适中且不刺眼",
        ],
    },
    {
        "id": "BLK-UI-BTN",
        "name": "轻触按键输入",
        "category": "ui",
        "classroom_friendly": True,
        "power_rail_in": "3.3V",
        "typical_draw_ma": 1,
        "parts": [
            {"lcsc": "C318884", "qty": 1, "role": "4P 贴片轻触按键"},
            {"lcsc": "C25804", "qty": 1, "role": "10kΩ 上拉电阻"},
        ],
        "rules": [
            "显式只接对角或对应常开端，未接多余同位脚同步连接，避免悬空报错",
        ],
    },
    {
        "id": "BLK-IO-I2C",
        "name": "标准 4Pin I2C 传感器接口",
        "category": "io",
        "classroom_friendly": True,
        "power_rail_in": "3.3V",
        "typical_draw_ma": 30,
        "parts": [
            {"lcsc": "C124378", "qty": 1, "role": "1x4P 2.54mm 传感器排针"},
            {"lcsc": "C23162", "qty": 2, "role": "SDA/SCL 4.7kΩ 上拉电阻"},
        ],
        "rules": [
            "丝印清晰标出线序（如 3V3 / GND / SDA / SCL），防学生插反烧模块",
            "同一条 I2C 总线若有多个接口，只保留一组 4.7kΩ 总线上拉",
        ],
    },
    {
        "id": "BLK-IO-SERVO",
        "name": "3Pin 舵机 / WS2812 大电流扩展口",
        "category": "io",
        "classroom_friendly": True,
        "power_rail_in": "5V",
        "typical_draw_ma": 500,
        "parts": [
            {"lcsc": "C45783", "qty": 1, "role": "舵机 5V 局部储能电容 22uF"},
        ],
        "rules": [
            "必须接在 5V 电源轨并走 ≥ 25 mil 粗线，严禁从 3.3V LDO 取电以免舵机启动时 MCU 掉电重启",
        ],
    },
    {
        "id": "BLK-MECH-HOLES",
        "name": "板框与 M2/M2.5 定位孔套件",
        "category": "mechanics",
        "classroom_friendly": True,
        "power_rail_in": "NONE",
        "typical_draw_ma": 0,
        "parts": [],
        "rules": [
            "四角布置非金属化定位孔（孔径 2.2mm 或 2.7mm / 3.2mm），孔心距板边 ≥ 3mm",
            "孔边周围 4mm 内避免布置高器件或走线，方便拧螺丝和给 ChatCAD 对孔做外壳",
        ],
    },
)

BLOCKS_BY_ID: dict[str, dict[str, Any]] = {block["id"]: block for block in VERIFIED_BLOCKS}


def list_blocks() -> dict[str, Any]:
    """Return all pre-verified building blocks and the LCSC basic parts catalog."""
    return {
        "success": True,
        "block_count": len(VERIFIED_BLOCKS),
        "blocks": list(VERIFIED_BLOCKS),
        "catalog_count": len(LCSC_PARTS_CATALOG),
        "parts_catalog": list(LCSC_PARTS_CATALOG),
        "jlc_free_prototype_limit": {
            "max_width_mm": JLC_FREE_MAX_WIDTH_MM,
            "max_height_mm": JLC_FREE_MAX_HEIGHT_MM,
            "layers_supported": [2, 4],
            "note": "实际是否免券以嘉立创下单页规则与用户账户余量为准",
        },
    }


def _parse_gpio_number(pin_name: str) -> int | None:
    text = pin_name.strip().upper()
    if text.startswith("GPIO"):
        suffix = text[4:].strip()
        if suffix.isdigit():
            return int(suffix)
    if text.startswith("IO") and text[2:].isdigit():
        return int(text[2:])
    return None


def _evidence_gates(spec_confirmed: bool) -> dict[str, str]:
    return {
        "spec_confirmed": "passed" if spec_confirmed else "pending",
        "eda_ready": "not_required_for_l1",
        "sch_erc_passed": "pending",
        "pcb_drc_passed": "pending",
        "visual_checked": "pending",
        "physical_bringup": "unverified",
    }


def plan_board(spec: dict[str, Any]) -> dict[str, Any]:
    """Run L1 zero-install Gate 0 review, power budget, pin check, and BOM estimate."""
    if not isinstance(spec, dict):
        raise ValueError("spec_must_be_object")

    project_name = str(spec.get("project_name") or spec.get("name") or "ChatPCB_Project").strip()
    board_width = float(spec.get("width_mm", 60.0))
    board_height = float(spec.get("height_mm", 50.0))
    layers = int(spec.get("layers", 2))
    mcu = str(spec.get("mcu") or "socket").strip()
    hand_solder = bool(spec.get("hand_solder", False))
    spec_confirmed = bool(spec.get("spec_confirmed", False))

    if board_width <= 0 or board_height <= 0:
        raise ValueError("board_dimensions_must_be_positive")
    if layers not in {2, 4}:
        raise ValueError("layers_must_be_2_or_4")

    raw_blocks = spec.get("blocks")
    if raw_blocks is None:
        selected_ids = ["BLK-PWR-USBC6", "BLK-MCU-SOCKET", "BLK-UI-LED", "BLK-IO-I2C", "BLK-MECH-HOLES"]
    elif isinstance(raw_blocks, list):
        selected_ids = [str(item).strip() for item in raw_blocks if str(item).strip()]
    else:
        raise ValueError("blocks_must_be_list")

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    questions: list[str] = []

    unknown_blocks = [bid for bid in selected_ids if bid not in BLOCKS_BY_ID]
    if unknown_blocks:
        errors.append({
            "code": "UNKNOWN_BLOCK",
            "message": f"包含未登记的电路积木: {', '.join(unknown_blocks)}",
            "fix": "调用 list-blocks 查看可用积木 ID",
        })

    # 1. 免费打样边界核查
    within_free_size = board_width <= JLC_FREE_MAX_WIDTH_MM and board_height <= JLC_FREE_MAX_HEIGHT_MM
    if not within_free_size:
        warnings.append({
            "code": "EXCEEDS_FREE_SIZE",
            "message": f"板框 {board_width:g}x{board_height:g}mm 超出 100x100mm 常见免费券上限，可能产生常规板费。",
            "fix": "确认是否必须该尺寸；若可缩小到 100x100mm 以内可省板费。",
        })

    # 2. 积木级电气/机械/供电核查
    active_blocks = [BLOCKS_BY_ID[bid] for bid in selected_ids if bid in BLOCKS_BY_ID]
    has_power_source = any(b["id"] in {"BLK-PWR-USBC6", "BLK-PWR-USBC16"} for b in active_blocks) or bool(spec.get("external_5v_supply"))
    has_ldo_33 = any(b["id"] == "BLK-PWR-LDO33" for b in active_blocks)
    has_esp32_s3 = any(b["id"] == "BLK-MCU-ESP32S3" for b in active_blocks) or "esp32-s3" in mcu.lower()
    has_holes = any(b["id"] == "BLK-MECH-HOLES" for b in active_blocks) or bool(spec.get("mounting_holes"))

    if not has_power_source:
        warnings.append({
            "code": "NO_POWER_INPUT_BLOCK",
            "message": "未选择供电输入积木（如 BLK-PWR-USBC6 或 BLK-PWR-USBC16），也没声明外部供电方式。",
            "fix": "请确认由板载 USB-C 供电还是由开发板插槽自带 USB 供电。",
        })
        questions.append("这块板子准备通过板载 Type-C 口统一供电，还是直接靠插在上面的开发板 USB 供电？")

    if has_esp32_s3 and not has_ldo_33 and "BLK-MCU-SOCKET" not in selected_ids:
        errors.append({
            "code": "MISSING_3V3_REGULATOR",
            "message": "选用了裸 ESP32-S3 模组但缺少 3.3V 稳压模块（BLK-PWR-LDO33）。",
            "fix": "加入 BLK-PWR-LDO33 或改用自带稳压的开发板插槽底板 BLK-MCU-SOCKET。",
        })

    if not has_holes:
        warnings.append({
            "code": "NO_MOUNTING_HOLES",
            "message": "未包含定位孔积木（BLK-MECH-HOLES），后续交接 ChatCAD 做外壳或亚克力底板将不便固定。",
            "fix": "建议加入 BLK-MECH-HOLES，在四角预留 M2.5 或 M3 螺丝孔。",
        })

    # 3. 电源电流预算与舵机电源轨防错
    power_rails = spec.get("power_rails") if isinstance(spec.get("power_rails"), dict) else {}
    total_3v3_ma = 0
    total_5v_ma = 0
    for block in active_blocks:
        rail = str(power_rails.get(block["id"]) or block.get("power_rail_in") or "").upper()
        draw = int(block.get("typical_draw_ma", 0))
        if block["id"] == "BLK-IO-SERVO" and rail in {"3.3V", "3V3"}:
            errors.append({
                "code": "SERVO_ON_3V3_RAIL",
                "message": "舵机/大电流扩展口（BLK-IO-SERVO）被分配在 3.3V 电源轨上，启动峰值电流会直接拉垮主控导致反复重启。",
                "fix": "将 BLK-IO-SERVO 改为直接从 5V 电源轨取电并走 >=25mil 粗线。",
            })
        if rail in {"3.3V", "3V3"}:
            total_3v3_ma += draw
        elif rail in {"5V"}:
            total_5v_ma += draw

    if total_3v3_ma > AMS1117_MAX_MA:
        errors.append({
            "code": "LDO_3V3_OVERCURRENT",
            "message": f"3.3V 负载预算约 {total_3v3_ma}mA，超出 AMS1117-3.3 标称上限 {AMS1117_MAX_MA}mA。",
            "fix": "把大电流外设移回 5V 轨，或换用降压 DC-DC 芯片。",
        })
    elif total_3v3_ma > AMS1117_SAFE_CONTINUOUS_MA:
        warnings.append({
            "code": "LDO_3V3_THERMAL_MARGIN",
            "message": f"3.3V 负载预算约 {total_3v3_ma}mA（超过 500mA 舒适区），AMS1117 可能会明显发热。",
            "fix": "确保 TAB 下方铺足散热铜皮，或减少 3.3V 负载。",
        })

    # 4. 引脚冲突检查
    pin_map = spec.get("pins") if isinstance(spec.get("pins"), dict) else {}
    seen_pins: dict[str, list[str]] = {}
    for net_name, raw_pin in pin_map.items():
        pin_str = str(raw_pin).strip()
        seen_pins.setdefault(pin_str.upper(), []).append(str(net_name))
        if has_esp32_s3:
            gpio = _parse_gpio_number(pin_str)
            if gpio in ESP32_S3_FORBIDDEN_GPIOS:
                errors.append({
                    "code": "ESP32_S3_FORBIDDEN_GPIO",
                    "message": f"网络 {net_name} 占用了 ESP32-S3 禁区引脚 {pin_str}（{ESP32_S3_FORBIDDEN_GPIOS[gpio]}），会导致无法启动或死机。",
                    "fix": "更换为安全通用 GPIO（如 GPIO4-18 / GPIO38-42）。",
                })
            elif gpio in ESP32_S3_CAUTION_GPIOS:
                warnings.append({
                    "code": "ESP32_S3_CAUTION_GPIO",
                    "message": f"网络 {net_name} 使用了敏感引脚 {pin_str}：{ESP32_S3_CAUTION_GPIOS[gpio]}。",
                    "fix": "确认外设不会在芯片上电瞬间把该脚强拉至错误电平。",
                })

    for pin_upper, nets in seen_pins.items():
        if len(nets) > 1:
            errors.append({
                "code": "DUPLICATE_PIN_ASSIGNMENT",
                "message": f"引脚 {pin_upper} 被多个功能重复占用：{', '.join(nets)}。",
                "fix": "为其中一个功能重新分配空闲引脚。",
            })

    # 5. BOM 合并、成本与手焊友好度估算
    bom_qty: dict[str, int] = {}
    bom_roles: dict[str, list[str]] = {}
    for block in active_blocks:
        for item in block.get("parts", []):
            lcsc = item["lcsc"]
            bom_qty[lcsc] = bom_qty.get(lcsc, 0) + int(item["qty"])
            bom_roles.setdefault(lcsc, []).append(item["role"])

    bom_items: list[dict[str, Any]] = []
    basic_kinds = 0
    extended_kinds = 0
    est_parts_cny = 0.0
    for lcsc, qty in bom_qty.items():
        part = PARTS_BY_LCSC.get(lcsc, {})
        lib_cls = part.get("library_class", "Unknown")
        if lib_cls == "Basic":
            basic_kinds += 1
        elif lib_cls == "Extended":
            extended_kinds += 1
        unit_est = float(part.get("unit_price_cny_est", 0.0))
        est_parts_cny += unit_est * qty
        solder = part.get("solderability", "unknown")
        if hand_solder and solder == "hard":
            warnings.append({
                "code": "HAND_SOLDER_RISK",
                "message": f"器件 {part.get('name', lcsc)}（{part.get('footprint')}）不利于手焊。",
                "fix": "若全程手焊，建议改用有外露引脚的封装或插槽。",
            })
        bom_items.append({
            "lcsc": lcsc,
            "name": part.get("name", lcsc),
            "footprint": part.get("footprint", "unknown"),
            "library_class": lib_cls,
            "solderability": solder,
            "qty_per_board": qty,
            "unit_price_cny_est": unit_est,
            "roles": bom_roles[lcsc],
        })

    est_feeder_fee = round(extended_kinds * EXTENDED_FEEDER_FEE_CNY, 2)
    if hand_solder and extended_kinds > 0:
        assembly_note = "若选择手焊，扩展库器件无需支付 SMT 换料费；若走嘉立创 SMT 贴片，扩展库预计按种类收取换料费。"
    else:
        assembly_note = "BOM 中已区分基础库与扩展库；接插件/排针建议设为不贴片或自焊以进一步省钱。"

    # 6. 跨模块交接契约（ChatCAD + ChatDuino）
    hole_margin = 4.0
    mounting_holes = spec.get("mounting_holes") or (
        [
            {"x": round(hole_margin, 2), "y": round(hole_margin, 2), "diameter_mm": 2.7},
            {"x": round(board_width - hole_margin, 2), "y": round(hole_margin, 2), "diameter_mm": 2.7},
            {"x": round(board_width - hole_margin, 2), "y": round(board_height - hole_margin, 2), "diameter_mm": 2.7},
            {"x": round(hole_margin, 2), "y": round(board_height - hole_margin, 2), "diameter_mm": 2.7},
        ]
        if has_holes
        else []
    )
    cad_handoff = {
        "board_width_mm": board_width,
        "board_height_mm": board_height,
        "board_thickness_mm": float(spec.get("board_thickness_mm", 1.6)),
        "mounting_holes": mounting_holes,
        "edge_connectors": [
            {"id": b["id"], "name": b["name"], "recommended_edge": "bottom_or_left"}
            for b in active_blocks
            if b["id"] in {"BLK-PWR-USBC6", "BLK-PWR-USBC16", "BLK-IO-I2C", "BLK-IO-SERVO"}
        ],
    }
    duino_handoff = {
        "mcu": mcu,
        "pin_assignments": dict(pin_map),
        "power_rails": {"5v_ma_est": total_5v_ma, "3v3_ma_est": total_3v3_ma},
    }

    gate_status = "blocked" if errors else ("needs_confirmation" if not spec_confirmed else "ready_for_l2")
    return {
        "success": len(errors) == 0,
        "mode": "L1_zero_install_plan",
        "project_name": project_name,
        "gate_status": gate_status,
        "board": {
            "width_mm": board_width,
            "height_mm": board_height,
            "layers": layers,
            "within_jlc_free_100x100": within_free_size,
            "mcu": mcu,
            "hand_solder": hand_solder,
        },
        "selected_blocks": [{"id": b["id"], "name": b["name"], "rules": b["rules"]} for b in active_blocks],
        "power_budget": {
            "rail_5v_ma_est": total_5v_ma,
            "rail_3v3_ma_est": total_3v3_ma,
            "ams1117_safe_continuous_ma": AMS1117_SAFE_CONTINUOUS_MA,
        },
        "bom_summary": {
            "line_items": len(bom_items),
            "basic_kinds": basic_kinds,
            "extended_kinds": extended_kinds,
            "parts_cost_per_board_cny_est": round(est_parts_cny, 2),
            "smt_extended_feeder_fee_cny_est": est_feeder_fee,
            "pricing_provenance": "estimated_reference_only",
            "note": assembly_note,
            "items": bom_items,
        },
        "errors": errors,
        "warnings": warnings,
        "open_questions": questions,
        "cad_handoff": cad_handoff,
        "duino_handoff": duino_handoff,
        "evidence_gates": _evidence_gates(spec_confirmed),
    }
