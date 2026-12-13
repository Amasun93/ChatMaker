"""Zero-build-tool native WeChat Mini Program project scaffolder."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, Sequence

from .capabilities import BLE_CONTRACT, CAPABILITIES


_VALID_APPID_RE = re.compile(r"^(?:touristappid|wx[0-9a-fA-F]{16})$")

_CAPABILITY_LABELS: dict[str, str] = {
    cap_id: item["name"] for cap_id, item in CAPABILITIES.items()
}


def validate_appid_input(appid: str | None) -> str:
    """Normalize and validate an AppID, rejecting gh_ raw IDs explicitly."""
    cleaned = (appid or "").strip() or "touristappid"
    if cleaned.startswith("gh_"):
        raise ValueError(
            "appid_cannot_be_raw_gh_id: `gh_` 开头的是原始账号 ID，不是开发用 AppID。"
            "请填写 wx 开头的 18 位 AppID，或留空使用默认占位 `touristappid`。"
        )
    if not _VALID_APPID_RE.match(cleaned):
        raise ValueError(
            "invalid_appid_format: AppID 必须是 `touristappid` 或 `wx` 开头的 18 位字母数字。"
        )
    return cleaned


def _build_app_json(capabilities: Sequence[str]) -> dict[str, Any]:
    app_cfg: dict[str, Any] = {
        "pages": ["pages/index/index"],
        "window": {
            "navigationBarTitleText": "ChatMini 传感与蓝牙工作台",
            "navigationBarBackgroundColor": "#0f172a",
            "navigationBarTextStyle": "white",
            "backgroundColor": "#f8fafc",
        },
        "style": "v2",
        "sitemapLocation": "sitemap.json",
    }
    permissions: dict[str, Any] = {}
    private_infos: list[str] = []
    for cap in capabilities:
        spec = CAPABILITIES.get(cap) or {}
        extra = spec.get("app_json") or {}
        if isinstance(extra.get("permission"), dict):
            permissions.update(extra["permission"])
        for info in extra.get("requiredPrivateInfos") or []:
            if info not in private_infos:
                private_infos.append(info)
    if permissions:
        app_cfg["permission"] = permissions
    if private_infos:
        app_cfg["requiredPrivateInfos"] = private_infos
    return app_cfg


def _utils_ble_js() -> str:
    return f"""// ChatMini <-> ChatDuino BLE helper (Nordic UART Service, 20-byte packet safe)
const SERVICE_UUID = '{BLE_CONTRACT["service_uuid"]}';
const RX_UUID = '{BLE_CONTRACT["rx_char_uuid"]}';
const TX_UUID = '{BLE_CONTRACT["tx_char_uuid"]}';

function utf8ToBuffer(text) {{
  const utf8 = unescape(encodeURIComponent(text));
  const bytes = new Uint8Array(utf8.length);
  for (let i = 0; i < utf8.length; i += 1) {{
    bytes[i] = utf8.charCodeAt(i);
  }}
  return bytes.buffer;
}}

function bufferToUtf8(buffer) {{
  const bytes = new Uint8Array(buffer);
  let raw = '';
  for (let i = 0; i < bytes.length; i += 1) {{
    raw += String.fromCharCode(bytes[i]);
  }}
  try {{
    return decodeURIComponent(escape(raw));
  }} catch (err) {{
    return raw;
  }}
}}

function initAdapter() {{
  return new Promise((resolve, reject) => {{
    wx.openBluetoothAdapter({{
      success: resolve,
      fail: reject,
    }});
  }});
}}

function scanDevices(onDevice) {{
  wx.onBluetoothDeviceFound((res) => {{
    (res.devices || []).forEach((dev) => {{
      if (dev.name || dev.localName) {{
        onDevice(dev);
      }}
    }});
  }});
  return new Promise((resolve, reject) => {{
    wx.startBluetoothDevicesDiscovery({{
      allowDuplicatesKey: false,
      success: resolve,
      fail: reject,
    }});
  }});
}}

function stopScan() {{
  return new Promise((resolve) => {{
    wx.stopBluetoothDevicesDiscovery({{ complete: resolve }});
  }});
}}

function findMatchingUuid(items, targetUuid) {{
  const upper = targetUuid.toUpperCase();
  const exact = items.find((item) => (item.uuid || '').toUpperCase() === upper);
  return exact || items[0] || null;
}}

function connectAndSubscribe(deviceId, onMessage) {{
  return new Promise((resolve, reject) => {{
    wx.createBLEConnection({{
      deviceId,
      timeout: 10000,
      success: () => {{
        wx.getBLEDeviceServices({{
          deviceId,
          success: (srvRes) => {{
            const service = findMatchingUuid(srvRes.services || [], SERVICE_UUID);
            if (!service) {{
              reject(new Error('未找到可用 BLE 服务'));
              return;
            }}
            wx.getBLEDeviceCharacteristics({{
              deviceId,
              serviceId: service.uuid,
              success: (charRes) => {{
                const chars = charRes.characteristics || [];
                const writeChar =
                  chars.find((c) => (c.uuid || '').toUpperCase() === RX_UUID) ||
                  chars.find((c) => c.properties && (c.properties.write || c.properties.writeNoResponse));
                const notifyChar =
                  chars.find((c) => (c.uuid || '').toUpperCase() === TX_UUID) ||
                  chars.find((c) => c.properties && (c.properties.notify || c.properties.indicate));

                if (!writeChar) {{
                  reject(new Error('未找到可写特征值'));
                  return;
                }}

                if (notifyChar) {{
                  wx.onBLECharacteristicValueChange((evt) => {{
                    if (typeof onMessage === 'function') {{
                      onMessage(bufferToUtf8(evt.value));
                    }}
                  }});
                  wx.notifyBLECharacteristicValueChange({{
                    deviceId,
                    serviceId: service.uuid,
                    characteristicId: notifyChar.uuid,
                    state: true,
                    complete: () => resolve({{ deviceId, serviceId: service.uuid, writeCharId: writeChar.uuid }}),
                  }});
                }} else {{
                  resolve({{ deviceId, serviceId: service.uuid, writeCharId: writeChar.uuid }});
                }}
              }},
              fail: reject,
            }});
          }},
          fail: reject,
        }});
      }},
      fail: reject,
    }});
  }});
}}

async function writeJsonLine(session, payload) {{
  const text = `${{JSON.stringify(payload)}}\\n`;
  const full = new Uint8Array(utf8ToBuffer(text));
  const chunkSize = {int(BLE_CONTRACT["max_packet_bytes"])};
  for (let offset = 0; offset < full.length; offset += chunkSize) {{
    const slice = full.slice(offset, offset + chunkSize);
    await new Promise((resolve, reject) => {{
      wx.writeBLECharacteristicValue({{
        deviceId: session.deviceId,
        serviceId: session.serviceId,
        characteristicId: session.writeCharId,
        value: slice.buffer,
        success: resolve,
        fail: reject,
      }});
    }});
  }}
}}

module.exports = {{
  SERVICE_UUID,
  RX_UUID,
  TX_UUID,
  initAdapter,
  scanDevices,
  stopScan,
  connectAndSubscribe,
  writeJsonLine,
}};
"""


def _utils_sensors_js() -> str:
    return """// Phone sensor and hardware-permission wrappers for WeChat Mini Programs

function startAccelerometer(onData, onError) {
  wx.onAccelerometerChange(onData);
  wx.startAccelerometer({
    interval: 'ui',
    fail: (err) => onError && onError(err),
  });
}

function stopAccelerometer() {
  wx.stopAccelerometer({});
  wx.offAccelerometerChange();
}

function startCompass(onData, onError) {
  wx.onCompassChange(onData);
  wx.startCompass({
    fail: (err) => onError && onError(err),
  });
}

function stopCompass() {
  wx.stopCompass({});
  wx.offCompassChange();
}

function startDeviceMotion(onData, onError) {
  wx.onDeviceMotionChange(onData);
  wx.startDeviceMotionListening({
    interval: 'ui',
    fail: (err) => onError && onError(err),
  });
}

function stopDeviceMotion() {
  wx.stopDeviceMotionListening({});
  wx.offDeviceMotionChange();
}

function scanQrCode() {
  return new Promise((resolve, reject) => {
    wx.scanCode({
      onlyFromCamera: false,
      success: resolve,
      fail: reject,
    });
  });
}

function tapFeedback() {
  wx.vibrateShort({ type: 'light' });
}

function setKeepAwake(keepScreenOn) {
  return new Promise((resolve) => {
    wx.setKeepScreenOn({ keepScreenOn, complete: resolve });
  });
}

module.exports = {
  startAccelerometer,
  stopAccelerometer,
  startCompass,
  stopCompass,
  startDeviceMotion,
  stopDeviceMotion,
  scanQrCode,
  tapFeedback,
  setKeepAwake,
};
"""


def _index_wxml(project_name: str, has_ble: bool, has_motion: bool, has_compass: bool, has_scan: bool, has_location: bool) -> str:
    ble_section = """
  <view class="card" wx:if="{{hasBle}}">
    <view class="card-header">
      <text class="card-title">蓝牙控硬件 (BLE NUS)</text>
      <text class="badge {{bleConnected ? 'badge-ok' : ''}}">{{bleConnected ? '已连接' : '未连接'}}</text>
    </view>
    <view class="btn-row">
      <button class="btn primary" bindtap="onScanBle">{{scanning ? '停止扫描' : '扫描附近蓝牙设备'}}</button>
      <button class="btn" bindtap="onSendPing" disabled="{{!bleConnected}}">发送 Ping</button>
      <button class="btn" bindtap="onToggleLed" disabled="{{!bleConnected}}">切换板载灯</button>
    </view>
    <view class="device-list" wx:if="{{devices.length}}">
      <view
        class="device-item"
        wx:for="{{devices}}"
        wx:key="deviceId"
        data-id="{{item.deviceId}}"
        data-name="{{item.name}}"
        bindtap="onConnectDevice"
      >
        <text class="device-name">{{item.name}}</text>
        <text class="device-sub">RSSI {{item.RSSI}} · 点击连接</text>
      </view>
    </view>
    <view class="log-box" wx:if="{{bleLog}}">
      <text class="log-text">{{bleLog}}</text>
    </view>
  </view>
""" if has_ble else ""

    motion_section = """
  <view class="card" wx:if="{{hasMotion}}">
    <view class="card-header">
      <text class="card-title">手机运动传感器</text>
      <button class="mini-btn" bindtap="onToggleSensors">{{sensorActive ? '停止采集' : '开启传感器'}}</button>
    </view>
    <view class="metric-grid">
      <view class="metric">
        <text class="metric-label">加速度 X / Y / Z</text>
        <text class="metric-val">{{accelText}}</text>
      </view>
      <view class="metric" wx:if="{{hasCompass}}">
        <text class="metric-label">电子罗盘朝向</text>
        <text class="metric-val">{{compassText}}</text>
      </view>
    </view>
  </view>
""" if (has_motion or has_compass) else ""

    tools_section = """
  <view class="card">
    <view class="card-header">
      <text class="card-title">手机能力快捷测试</text>
    </view>
    <view class="btn-row">
      <button class="btn" bindtap="onVibrate">短震反馈</button>
      <button class="btn" wx:if="{{hasScan}}" bindtap="onScanCode">扫码读取</button>
      <button class="btn" wx:if="{{hasLocation}}" bindtap="onReadLocation">获取定位</button>
    </view>
    <view class="log-box" wx:if="{{toolResult}}">
      <text class="log-text">{{toolResult}}</text>
    </view>
  </view>
""" if (has_scan or has_location or True) else ""

    return f"""<view class="page">
  <view class="hero">
    <text class="hero-title">{project_name}</text>
    <text class="hero-sub">ChatMini 原生微信小程序 · 手机传感器与硬件联调面板</text>
  </view>
{ble_section}
{motion_section}
{tools_section}
</view>
"""


def _index_wxss() -> str:
    return """.page {
  min-height: 100vh;
  padding: 28rpx;
  background: #f1f5f9;
  color: #0f172a;
  box-sizing: border-box;
}

.hero {
  background: #0f172a;
  color: #f8fafc;
  padding: 28rpx;
  border-radius: 20rpx;
  margin-bottom: 24rpx;
}

.hero-title {
  display: block;
  font-size: 38rpx;
  font-weight: 700;
}

.hero-sub {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #cbd5e1;
}

.card {
  background: #ffffff;
  border-radius: 20rpx;
  padding: 24rpx;
  margin-bottom: 22rpx;
  box-shadow: 0 4rpx 18rpx rgba(15, 23, 42, 0.06);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18rpx;
}

.card-title {
  font-size: 30rpx;
  font-weight: 600;
}

.badge {
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: #e2e8f0;
  color: #475569;
}

.badge-ok {
  background: #dcfce7;
  color: #166534;
}

.btn-row {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}

.btn {
  min-height: 84rpx;
  line-height: 84rpx;
  padding: 0 24rpx;
  font-size: 26rpx;
  border-radius: 14rpx;
  background: #e2e8f0;
  color: #0f172a;
}

.btn.primary {
  background: #0284c7;
  color: #ffffff;
}

.mini-btn {
  min-height: 64rpx;
  line-height: 64rpx;
  font-size: 24rpx;
  padding: 0 20rpx;
  border-radius: 12rpx;
  background: #0f172a;
  color: #ffffff;
}

.device-list {
  margin-top: 18rpx;
  border-top: 1rpx solid #e2e8f0;
}

.device-item {
  padding: 18rpx 8rpx;
  border-bottom: 1rpx solid #f1f5f9;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.device-name {
  font-size: 28rpx;
  font-weight: 500;
}

.device-sub {
  font-size: 22rpx;
  color: #64748b;
}

.metric-grid {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.metric {
  background: #f8fafc;
  padding: 18rpx;
  border-radius: 14rpx;
}

.metric-label {
  display: block;
  font-size: 22rpx;
  color: #64748b;
}

.metric-val {
  display: block;
  margin-top: 6rpx;
  font-size: 28rpx;
  font-weight: 600;
}

.log-box {
  margin-top: 16rpx;
  padding: 16rpx;
  background: #f8fafc;
  border-radius: 12rpx;
}

.log-text {
  font-size: 24rpx;
  color: #334155;
  word-break: break-all;
}
"""


def _index_js(has_ble: bool, has_motion: bool, has_compass: bool, has_scan: bool, has_location: bool) -> str:
    ble_import = "const ble = require('../../utils/ble');\n" if has_ble else ""
    ble_methods = """
  onScanBle() {
    if (this.data.scanning) {
      ble.stopScan();
      this.setData({ scanning: false });
      return;
    }
    this.setData({ devices: [], scanning: true, bleLog: '正在初始化蓝牙并扫描附近设备...' });
    ble.initAdapter()
      .then(() => ble.scanDevices((dev) => {
        const list = this.data.devices.slice();
        if (!list.some((d) => d.deviceId === dev.deviceId)) {
          list.push({
            deviceId: dev.deviceId,
            name: dev.name || dev.localName || '未命名设备',
            RSSI: dev.RSSI || 0,
          });
          this.setData({ devices: list });
        }
      }))
      .catch((err) => {
        this.setData({
          scanning: false,
          bleLog: `蓝牙初始化失败（请确认手机蓝牙与定位已开启）: ${err.errMsg || err.message || err}`,
        });
      });
  },

  onConnectDevice(evt) {
    const { id, name } = evt.currentTarget.dataset;
    ble.stopScan();
    this.setData({ scanning: false, bleLog: `正在连接 ${name}...` });
    ble.connectAndSubscribe(id, (msg) => {
      this.setData({ bleLog: `收到硬件回传: ${msg}` });
    })
      .then((session) => {
        this.bleSession = session;
        sensors.tapFeedback();
        this.setData({ bleConnected: true, bleLog: `已连接 ${name}` });
      })
      .catch((err) => {
        this.setData({ bleConnected: false, bleLog: `连接失败: ${err.errMsg || err.message || err}` });
      });
  },

  onSendPing() {
    if (!this.bleSession) return;
    ble.writeJsonLine(this.bleSession, { cmd: 'ping' })
      .then(() => this.setData({ bleLog: '已发送 ping 指令' }))
      .catch((err) => this.setData({ bleLog: `发送失败: ${err.errMsg || err.message || err}` }));
  },

  onToggleLed() {
    if (!this.bleSession) return;
    const next = !this.data.ledOn;
    ble.writeJsonLine(this.bleSession, { cmd: 'led', on: next ? 1 : 0 })
      .then(() => {
        sensors.tapFeedback();
        this.setData({ ledOn: next, bleLog: `已发送灯控指令 on=${next ? 1 : 0}` });
      })
      .catch((err) => this.setData({ bleLog: `发送失败: ${err.errMsg || err.message || err}` }));
  },
""" if has_ble else ""

    location_method = """
  onReadLocation() {
    wx.getLocation({
      type: 'wgs84',
      success: (res) => {
        this.setData({
          toolResult: `经度 ${res.longitude.toFixed(5)}, 纬度 ${res.latitude.toFixed(5)}`,
        });
      },
      fail: (err) => {
        this.setData({ toolResult: `获取定位失败: ${err.errMsg || err}` });
      },
    });
  },
""" if has_location else ""

    scan_method = """
  onScanCode() {
    sensors.scanQrCode()
      .then((res) => {
        sensors.tapFeedback();
        this.setData({ toolResult: `扫码内容: ${res.result}` });
      })
      .catch((err) => {
        this.setData({ toolResult: `扫码取消或失败: ${err.errMsg || err}` });
      });
  },
""" if has_scan else ""

    return f"""const sensors = require('../../utils/sensors');
{ble_import}
Page({{
  data: {{
    hasBle: {str(has_ble).lower()},
    hasMotion: {str(has_motion).lower()},
    hasCompass: {str(has_compass).lower()},
    hasScan: {str(has_scan).lower()},
    hasLocation: {str(has_location).lower()},
    scanning: false,
    bleConnected: false,
    ledOn: false,
    devices: [],
    bleLog: '',
    sensorActive: false,
    accelText: '未开启',
    compassText: '未开启',
    toolResult: '',
  }},

  onLoad() {{
    sensors.setKeepAwake(true);
  }},

  onUnload() {{
    if (this.data.sensorActive) {{
      sensors.stopAccelerometer();
      if (this.data.hasCompass) sensors.stopCompass();
    }}
    if (this.data.scanning && typeof ble !== 'undefined') {{
      ble.stopScan();
    }}
  }},

  onToggleSensors() {{
    if (this.data.sensorActive) {{
      sensors.stopAccelerometer();
      if (this.data.hasCompass) sensors.stopCompass();
      this.setData({{ sensorActive: false }});
      return;
    }}
    sensors.startAccelerometer((res) => {{
      this.setData({{
        accelText: `${{res.x.toFixed(2)}} / ${{res.y.toFixed(2)}} / ${{res.z.toFixed(2)}}`,
      }});
    }});
    if (this.data.hasCompass) {{
      sensors.startCompass((res) => {{
        this.setData({{ compassText: `${{Math.round(res.direction)}}°` }});
      }});
    }}
    this.setData({{ sensorActive: true }});
  }},

  onVibrate() {{
    sensors.tapFeedback();
    this.setData({{ toolResult: '已触发手机短震动反馈' }});
  }},
{scan_method}{location_method}{ble_methods}}});
"""


def _esp32_ble_firmware_ino() -> str:
    return f"""// ChatMini <-> ChatDuino ESP32 BLE NUS Reference Firmware
// Non-blocking heartbeat using millis(); no delay() in loop().
// Service UUID: {BLE_CONTRACT["service_uuid"]}
// RX UUID (Phone -> ESP32): {BLE_CONTRACT["rx_char_uuid"]}
// TX UUID (ESP32 -> Phone): {BLE_CONTRACT["tx_char_uuid"]}

#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

#define SERVICE_UUID "{BLE_CONTRACT["service_uuid"]}"
#define CHAR_RX_UUID "{BLE_CONTRACT["rx_char_uuid"]}"
#define CHAR_TX_UUID "{BLE_CONTRACT["tx_char_uuid"]}"

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

BLECharacteristic *pTxCharacteristic = nullptr;
volatile bool deviceConnected = false;
String rxBuffer = "";
unsigned long lastHeartbeatMs = 0;

class ChatMiniServerCallbacks : public BLEServerCallbacks {{
  void onConnect(BLEServer *pServer) override {{
    deviceConnected = true;
  }}
  void onDisconnect(BLEServer *pServer) override {{
    deviceConnected = false;
    BLEDevice::startAdvertising();
  }}
}};

void handleJsonLine(const String &line) {{
  Serial.print("[RX] ");
  Serial.println(line);
  if (line.indexOf("\\"cmd\\":\\"led\\"") >= 0) {{
    bool turnOn = line.indexOf("\\"on\\":1") >= 0 || line.indexOf("\\"on\\":true") >= 0;
    digitalWrite(LED_BUILTIN, turnOn ? HIGH : LOW);
    if (deviceConnected && pTxCharacteristic) {{
      String ack = String("{{\\"event\\":\\"led\\",\\"on\\":") + (turnOn ? "1" : "0") + "}}\\n";
      pTxCharacteristic->setValue(ack.c_str());
      pTxCharacteristic->notify();
    }}
  }} else if (line.indexOf("\\"cmd\\":\\"ping\\"") >= 0) {{
    if (deviceConnected && pTxCharacteristic) {{
      String pong = String("{{\\"event\\":\\"pong\\",\\"uptime_ms\\":") + String(millis()) + "}}\\n";
      pTxCharacteristic->setValue(pong.c_str());
      pTxCharacteristic->notify();
    }}
  }}
}}

class ChatMiniRxCallbacks : public BLECharacteristicCallbacks {{
  void onWrite(BLECharacteristic *pCharacteristic) override {{
    String chunk = pCharacteristic->getValue().c_str();
    rxBuffer += chunk;
    int newlineIdx = rxBuffer.indexOf('\\n');
    while (newlineIdx >= 0) {{
      String line = rxBuffer.substring(0, newlineIdx);
      line.trim();
      if (line.length() > 0) {{
        handleJsonLine(line);
      }}
      rxBuffer = rxBuffer.substring(newlineIdx + 1);
      newlineIdx = rxBuffer.indexOf('\\n');
    }}
  }}
}};

void setup() {{
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  BLEDevice::init("ChatMini-ESP32");
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new ChatMiniServerCallbacks());

  BLEService *pService = pServer->createService(SERVICE_UUID);
  pTxCharacteristic = pService->createCharacteristic(
    CHAR_TX_UUID,
    BLECharacteristic::PROPERTY_NOTIFY
  );
  pTxCharacteristic->addDescriptor(new BLE2902());

  BLECharacteristic *pRxCharacteristic = pService->createCharacteristic(
    CHAR_RX_UUID,
    BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR
  );
  pRxCharacteristic->setCallbacks(new ChatMiniRxCallbacks());

  pService->start();
  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();
  Serial.println("ChatMini BLE ready: ChatMini-ESP32");
}}

void loop() {{
  unsigned long now = millis();
  if (deviceConnected && (now - lastHeartbeatMs >= 3000)) {{
    lastHeartbeatMs = now;
    String hb = String("{{\\"event\\":\\"heartbeat\\",\\"uptime_ms\\":") + String(now) + "}}\\n";
    pTxCharacteristic->setValue(hb.c_str());
    pTxCharacteristic->notify();
  }}
}}
"""


def scaffold_project(
    output_dir: Path,
    *,
    project_name: str = "ChatMini Lab",
    appid: str = "touristappid",
    capabilities: Sequence[str] | None = None,
    include_ble_firmware: bool = False,
) -> dict[str, Any]:
    """Generate a native build-free WeChat Mini Program project directory."""
    resolved_appid = validate_appid_input(appid)
    cap_list = list(capabilities) if capabilities else ["ble_hardware", "accelerometer", "haptics_device"]
    unknown = [cap for cap in cap_list if cap not in CAPABILITIES]
    if unknown:
        raise ValueError(f"unknown_capabilities:{','.join(unknown)}")

    target = Path(output_dir).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    (target / "pages" / "index").mkdir(parents=True, exist_ok=True)
    (target / "utils").mkdir(parents=True, exist_ok=True)

    has_ble = "ble_hardware" in cap_list
    has_motion = any(c in cap_list for c in ("accelerometer", "gyroscope", "device_motion"))
    has_compass = "compass" in cap_list
    has_scan = "camera_scan" in cap_list
    has_location = "location_gps" in cap_list

    written_files: list[str] = []

    def write_rel(rel_path: str, content: str) -> None:
        dest = target / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        written_files.append(rel_path)

    project_config = {
        "description": f"{project_name} (generated by ChatMaker ChatMini)",
        "packOptions": {"ignore": [{"value": "firmware", "type": "folder"}]},
        "setting": {
            "urlCheck": True,
            "es6": True,
            "enhance": True,
            "postcss": True,
            "minified": True,
        },
        "compileType": "miniprogram",
        "appid": resolved_appid,
        "projectname": project_name,
        "condition": {},
    }
    private_config = {
        "description": "项目私有配置（本地调试开关，无需写入敏感密钥）",
        "setting": {
            "urlCheck": False,
        },
    }
    sitemap = {
        "desc": "关于本文件的更多信息，请参考文档 https://developers.weixin.qq.com/miniprogram/dev/framework/sitemap.html",
        "rules": [{"action": "allow", "page": "*"}],
    }

    write_rel("project.config.json", json.dumps(project_config, ensure_ascii=False, indent=2) + "\n")
    write_rel("project.private.config.json", json.dumps(private_config, ensure_ascii=False, indent=2) + "\n")
    write_rel("sitemap.json", json.dumps(sitemap, ensure_ascii=False, indent=2) + "\n")
    write_rel("app.json", json.dumps(_build_app_json(cap_list), ensure_ascii=False, indent=2) + "\n")
    write_rel(
        "app.js",
        "App({\n  onLaunch() {\n    // ChatMini starter lifecycle\n  },\n});\n",
    )
    write_rel(
        "app.wxss",
        "page {\n  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', sans-serif;\n}\n",
    )
    write_rel("utils/sensors.js", _utils_sensors_js())
    if has_ble:
        write_rel("utils/ble.js", _utils_ble_js())
    write_rel(
        "pages/index/index.json",
        json.dumps({"navigationBarTitleText": project_name}, ensure_ascii=False, indent=2) + "\n",
    )
    write_rel(
        "pages/index/index.wxml",
        _index_wxml(project_name, has_ble, has_motion, has_compass, has_scan, has_location),
    )
    write_rel("pages/index/index.wxss", _index_wxss())
    write_rel("pages/index/index.js", _index_js(has_ble, has_motion, has_compass, has_scan, has_location))

    cap_summary = "\n".join(f"- `{c}`: {_CAPABILITY_LABELS[c]}" for c in cap_list)
    readme_text = f"""# {project_name}

由 ChatMaker `ChatMini` 生成的原生微信小程序工程（零构建工具依赖，微信开发者工具打开即用）。

## 已启用手机能力
{cap_summary}

## 快速使用
1. 打开「微信开发者工具」并扫码登录（初次体验选测试号即可，如需更换成你自己的测试/正式 AppID，修改 `project.config.json` 中的 `appid`，切勿填入 `gh_` 原始 ID 或任何 `AppSecret`）。
2. 如需通过命令行自动拉起或预览，在微信开发者工具【设置 → 安全设置】中打开「服务端口」。
3. Android 真机测试 BLE 蓝牙前，请确认手机蓝牙和系统定位开关均已打开。
"""
    write_rel("README.md", readme_text)

    if include_ble_firmware:
        write_rel("firmware/esp32_chatmini_ble.ino", _esp32_ble_firmware_ino())

    return {
        "success": True,
        "project_dir": str(target),
        "project_name": project_name,
        "appid": resolved_appid,
        "capabilities": cap_list,
        "files_written": written_files,
        "ble_firmware_included": bool(include_ble_firmware),
        "evidence_gates": {
            "spec_confirmed": True,
            "scaffold_generated": True,
            "static_audit_passed": False,
            "real_phone_and_hardware_verified": "unverified",
        },
    }
