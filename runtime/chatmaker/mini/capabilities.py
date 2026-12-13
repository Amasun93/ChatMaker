"""Phone sensor, permission, and BLE capability catalog for ChatMini."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping


BLE_CONTRACT: dict[str, Any] = {
    "protocol": "ble_nus",
    "display_name": "Nordic UART Service (NUS) JSON-Lines",
    "service_uuid": "6E400001-B5A3-F393-E0A9-E50E24DCCA9E",
    "rx_char_uuid": "6E400002-B5A3-F393-E0A9-E50E24DCCA9E",
    "tx_char_uuid": "6E400003-B5A3-F393-E0A9-E50E24DCCA9E",
    "max_packet_bytes": 20,
    "framing": "utf8_json_lines",
    "sample_phone_to_board": [
        {"cmd": "ping"},
        {"cmd": "led", "on": 1},
        {"cmd": "sensor", "ax": 0.02, "ay": -0.11, "az": 0.98},
    ],
    "sample_board_to_phone": [
        {"event": "pong", "board": "esp32", "uptime_ms": 12340},
        {"event": "telemetry", "temp_c": 26.4},
    ],
    "notes": [
        "微信小程序原生支持低功耗蓝牙 (BLE)，不要求网页蓝牙 (Web Bluetooth)。",
        "Android 手机扫描附近蓝牙设备通常要求同时开启手机蓝牙与系统位置定位开关。",
        "默认按 20 字节分包写入特征值，兼容绝大多数 iOS/Android 默认 ATT MTU。",
    ],
}

CAPABILITIES: dict[str, dict[str, Any]] = {
    "ble_hardware": {
        "id": "ble_hardware",
        "name": "手机低功耗蓝牙 (BLE) 控硬件",
        "category": "connectivity",
        "apis": [
            "wx.openBluetoothAdapter",
            "wx.startBluetoothDevicesDiscovery",
            "wx.createBLEConnection",
            "wx.getBLEDeviceServices",
            "wx.getBLEDeviceCharacteristics",
            "wx.notifyBLECharacteristicValueChange",
            "wx.writeBLECharacteristicValue",
        ],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "iOS 首次会弹出蓝牙权限授权框；Android 需确认手机蓝牙与定位服务均已开启。",
    },
    "accelerometer": {
        "id": "accelerometer",
        "name": "三轴加速度计（摇一摇 / 倾斜角度）",
        "category": "motion_sensor",
        "apis": ["wx.startAccelerometer", "wx.onAccelerometerChange", "wx.stopAccelerometer"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "适合做手机倾角遥控小车、摇一摇触发或跌倒/姿态演示；真机采样频率可选 game (20ms) 或 ui (60ms)。",
    },
    "gyroscope": {
        "id": "gyroscope",
        "name": "三轴陀螺仪（角速度 / 旋转动作）",
        "category": "motion_sensor",
        "apis": ["wx.startGyroscope", "wx.onGyroscopeChange", "wx.stopGyroscope"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "部分入门级安卓机可能缺少硬件陀螺仪，需在 fail 回调中提示降级。",
    },
    "device_motion": {
        "id": "device_motion",
        "name": "设备融合姿态（alpha / beta / gamma 欧拉角）",
        "category": "motion_sensor",
        "apis": [
            "wx.startDeviceMotionListening",
            "wx.onDeviceMotionChange",
            "wx.stopDeviceMotionListening",
        ],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "直接给出手机前后俯仰与左右翻滚角度，适合云台、机械臂与遥控飞行器控制。",
    },
    "compass": {
        "id": "compass",
        "name": "电子罗盘 / 磁力计朝向",
        "category": "motion_sensor",
        "apis": ["wx.startCompass", "wx.onCompassChange", "wx.stopCompass"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "输出 0~360 度正北夹角，接近强磁铁或电机时可能短暂干扰。",
    },
    "camera_scan": {
        "id": "camera_scan",
        "name": "扫码与相机视觉采集",
        "category": "media_hardware",
        "apis": ["wx.scanCode", "wx.createCameraContext", "<camera>"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "wx.scanCode 无需组件声明即可扫码配网；使用 <camera> 实时拍照需用户授予相机权限。",
    },
    "microphone_audio": {
        "id": "microphone_audio",
        "name": "麦克风录音与语音采集",
        "category": "media_hardware",
        "apis": ["wx.getRecorderManager", "wx.authorize(scope.record)"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "支持 AAC/MP3/PCM 录音或帧数据监听，上线前需在小程序后台补充麦克风隐私说明。",
    },
    "location_gps": {
        "id": "location_gps",
        "name": "GPS 定位与经纬度",
        "category": "location",
        "apis": ["wx.getLocation", "wx.onLocationChange"],
        "app_json": {
            "permission": {
                "scope.userLocation": {
                    "desc": "用于获取当前位置并与本地设备或记录数据关联"
                }
            },
            "requiredPrivateInfos": ["getLocation"],
        },
        "test_account_supported": True,
        "os_notes": "必须在 app.json 同时声明 permission.scope.userLocation 与 requiredPrivateInfos，否则真机直接报错。",
    },
    "nfc_tag": {
        "id": "nfc_tag",
        "name": "手机 NFC 贴纸/卡片读写",
        "category": "connectivity",
        "apis": ["wx.getNFCAdapter"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "Android 支持较完整（NDEF/IsoDep/MifareClassic）；iOS 仅支持读 NDEF 标签且依赖机型系统版本。",
    },
    "haptics_device": {
        "id": "haptics_device",
        "name": "震动反馈、屏幕常亮、亮度与电量",
        "category": "device_state",
        "apis": [
            "wx.vibrateShort",
            "wx.vibrateLong",
            "wx.setKeepScreenOn",
            "wx.setScreenBrightness",
            "wx.getBatteryInfo",
        ],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "用于遥控器按压震动、防息屏与低电量提示，无需额外弹窗授权。",
    },
    "lan_udp_ws": {
        "id": "lan_udp_ws",
        "name": "局域网 UDP / WebSocket（连 ESP32 热点）",
        "category": "connectivity",
        "apis": ["wx.createUDPSocket", "wx.connectSocket", "wx.startLocalServiceDiscovery"],
        "app_json": {},
        "test_account_supported": True,
        "os_notes": "手机连上 ESP32 SoftAP 后可用 UDP 局域网直控；真机若走 wx.request/WebSocket 本地 IP 需开启调试模式或配置局域网合法协议。",
    },
}


def list_capabilities() -> dict[str, Any]:
    """Return all supported phone sensor/permission capabilities and BLE contract."""
    return {
        "success": True,
        "capabilities": [deepcopy(item) for item in CAPABILITIES.values()],
        "capability_ids": list(CAPABILITIES.keys()),
        "ble_contract": deepcopy(BLE_CONTRACT),
    }


def _merge_app_json_config(selected_ids: list[str]) -> dict[str, Any]:
    merged_permissions: dict[str, Any] = {}
    private_infos: list[str] = []
    for cap_id in selected_ids:
        entry = CAPABILITIES.get(cap_id, {})
        app_cfg = entry.get("app_json") or {}
        if isinstance(app_cfg.get("permission"), dict):
            merged_permissions.update(deepcopy(app_cfg["permission"]))
        for info in app_cfg.get("requiredPrivateInfos") or []:
            if info not in private_infos:
                private_infos.append(info)
    config: dict[str, Any] = {}
    if merged_permissions:
        config["permission"] = merged_permissions
    if private_infos:
        config["requiredPrivateInfos"] = private_infos
    return config


def plan_mini(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Build a zero-install Mini Program plan from user goal, capabilities, and board."""
    goal = str(spec.get("goal") or "").strip()
    raw_caps = spec.get("capabilities")
    if isinstance(raw_caps, list) and raw_caps:
        requested = [str(item).strip() for item in raw_caps if str(item).strip()]
    else:
        requested = ["ble_hardware", "accelerometer", "haptics_device"]

    unknown = [cap for cap in requested if cap not in CAPABILITIES]
    valid = [cap for cap in requested if cap in CAPABILITIES]
    if not valid and unknown:
        return {
            "success": False,
            "error": "unknown_capabilities",
            "unknown_capabilities": unknown,
            "supported_capabilities": list(CAPABILITIES.keys()),
        }

    board_id = str(spec.get("board") or spec.get("board_id") or "").strip() or None
    account_mode = str(spec.get("account_mode") or "test").strip().lower()
    if account_mode not in {"test", "formal"}:
        account_mode = "test"

    needs_ble = "ble_hardware" in valid
    app_json_declarations = _merge_app_json_config(valid)
    notes = [
        "默认生成零构建依赖的原生微信小程序代码（WXML/WXSS/JS/JSON），微信开发者工具打开即跑。",
        "公开仓库与模板默认使用 touristappid 占位；开发时请只提供 wx 开头的 AppID，切勿把 AppSecret 写入前端代码或聊天窗口。",
        "请区分 wx 开头的 AppID 与 gh_ 开头的原始 ID，不要把 gh_ 账号填进 project.config.json 的 appid。",
    ]
    if account_mode == "test":
        notes.append("当前为测试号/原型模式：测试号不支持自定义名称或公开发布上线，适合本机与手机扫码联调；正式对外上线需另行注册独立邮箱小程序并完成 ICP 备案。")
    if needs_ble:
        notes.append("已包含蓝牙 BLE 控硬件能力：将采用 Nordic UART Service (NUS) + 20 字节分包 JSON-lines 协议，可与 ChatDuino 固件直接配对。")
    if board_id:
        notes.append(f"已关联目标硬件板型 `{board_id}`：建议先用 `chatmaker-route` 或 `$chatduino` 核对具体板卡蓝牙/Wi-Fi 引脚约束。")

    return {
        "success": True,
        "goal": goal or "微信小程序与手机传感器交互原型",
        "account_mode": account_mode,
        "selected_capabilities": [deepcopy(CAPABILITIES[cap]) for cap in valid],
        "unknown_capabilities": unknown,
        "app_json_declarations": app_json_declarations,
        "needs_ble_contract": needs_ble,
        "ble_contract": deepcopy(BLE_CONTRACT) if needs_ble else None,
        "board_id": board_id,
        "beginner_notes": notes,
        "evidence_gates": {
            "spec_confirmed": True,
            "scaffold_generated": False,
            "static_audit_passed": False,
            "devtools_ready": False,
            "cli_preview_generated": False,
            "real_phone_and_hardware_verified": "unverified",
        },
    }
