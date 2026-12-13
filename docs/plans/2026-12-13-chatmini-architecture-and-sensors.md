# ChatMini Architecture: WeChat Mini Program, Phone Sensors & BLE Hardware Control

Date: 2026-12-13
Status: Implemented v0.1

## 1. Why ChatMini Is Independent From ChatWeb

`ChatWeb` focuses on zero-install, single-file HTML/CSS/JavaScript tools that open directly in any desktop or mobile browser. WeChat Mini Programs differ in three structural ways:

1. **Dedicated Runtime & Syntax**: Mini Programs use `WXML` / `WXSS` / `JS` / `JSON` (`app.json`, `project.config.json`) rather than standard browser HTML.
2. **Phone Sensors & Hardware Privileges**: Inside WeChat, ordinary web pages (`ChatWeb`) cannot reliably invoke Web Bluetooth (BLE) on iOS/Android, whereas Mini Programs have official native APIs for **BLE (`wx.openBluetoothAdapter` / `wx.createBLEConnection`)**, **accelerometer / gyroscope / device motion / compass**, **camera & QR scan**, **microphone**, **GPS location**, **NFC**, **haptics**, and **local-network UDP/WebSocket**.
3. **Optional Desktop Toolchain & Account Gate**: Local preview and real-phone QR debugging require **WeChat DevTools (`微信开发者工具`)**, WeChat QR login, an AppID (`touristappid` or test account for prototyping; formal AppID + ICP filing for public release), and turning on the IDE Service Port.

Keeping `ChatMini` as the 6th internal specialist under `ChatMaker` preserves `ChatWeb` as a zero-friction browser path while giving beginners, hackathon teams, and hardware makers a dedicated Mini Program + BLE/sensor workflow.

## 2. Two-Layer Progressive Workflow

- **L1 (Zero-Install Planning, Scaffolding & Static Audit — Default)**
  - `chatmaker-mini` with `list-capabilities` and `plan-mini` maps user goals into phone sensor/permission lists, `app.json` declarations, and `ChatDuino` BLE communication contracts.
  - `scaffold` generates a build-tool-free native Mini Program (`WXML`/`WXSS`/`JS`/`JSON`), defaulting `appid` to `"touristappid"` (never hardcoding private AppIDs or `AppSecret` in templates).
  - `audit` performs offline static verification: catches missing `app.json` / page files, rejects `gh_` raw IDs mistakenly placed in `appid`, blocks leaked `AppSecret` literals, checks `requiredPrivateInfos` / `permission` declarations for location APIs, and checks basic WXML tag balance.
- **L2 (Optional Local DevTools & Real-Phone Preview — User Confirmation Required)**
  - `devtools-status` probes `WECHAT_DEVTOOLS_CLI`, `PATH`, and common Windows/macOS install locations (`cli.bat`, `wechatidecli.cmd`, `cli`) read-only.
  - If WeChat DevTools is missing, `install-devtools` (without `confirmed: true`) stops and returns a plain-language confirmation prompt, download size, and official URLs from `runtime_sources.json`. Silent installation never runs without explicit user consent.
  - Once installed, logged in via WeChat QR code, and with **Settings -> Security Settings -> Service Port** enabled, `open` and `preview` invoke the DevTools CLI to launch the project and generate a mobile preview QR code.

## 3. Phone Sensors & Permissions Catalog

`ChatMini` models 11 beginner-accessible phone capabilities:

1. `ble_hardware`: BLE central control & telemetry (`wx.openBluetoothAdapter` -> `createBLEConnection` -> `notifyBLECharacteristicValueChange` -> `writeBLECharacteristicValue`)
2. `accelerometer`: 3-axis tilt / shake / step sensing (`wx.startAccelerometer`, `wx.onAccelerometerChange`)
3. `gyroscope`: Angular velocity & rotation (`wx.startGyroscope`, `wx.onGyroscopeChange`)
4. `device_motion`: Fused orientation alpha/beta/gamma (`wx.startDeviceMotionListening`, `wx.onDeviceMotionChange`)
5. `compass`: Magnetic heading (`wx.startCompass`, `wx.onCompassChange`)
6. `camera_scan`: QR/barcode scanning & camera (`wx.scanCode`, `<camera>`)
7. `microphone_audio`: Voice/sound recording (`wx.getRecorderManager`)
8. `location_gps`: GPS coordinates & speed (`wx.getLocation`, requires `requiredPrivateInfos` + `permission.scope.userLocation`)
9. `nfc_tag`: HCE / tag reading (`wx.getNFCAdapter`)
10. `haptics_device`: Vibration, keep-screen-on, battery, screen brightness (`wx.vibrateShort`, `wx.setKeepScreenOn`, `wx.getBatteryInfo`)
11. `lan_udp_ws`: Local-network UDP/WebSocket control for ESP32 Wi-Fi/AP mode (`wx.createUDPSocket`, `wx.connectSocket`)

## 4. ChatMini <-> ChatDuino BLE Protocol Contract

To make phone-to-ESP32 hardware projects work out of the box across `ChatMini` and `ChatDuino`, the default BLE profile uses the **Nordic UART Service (NUS)**:

- Service UUID: `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`
- RX Characteristic (Phone -> ESP32, Write / WriteWithoutResponse): `6E400002-B5A3-F393-E0A9-E50E24DCCA9E`
- TX Characteristic (ESP32 -> Phone, Notify): `6E400003-B5A3-F393-E0A9-E50E24DCCA9E`
- Framing: UTF-8 JSON-lines (`\n`-terminated), automatically chunked into <= 20-byte packets on the Mini Program side to avoid default BLE MTU truncation across iOS/Android phones.

Example commands:
- Phone -> Board: `{"cmd":"ping"}\n`, `{"cmd":"led","on":1}\n`, `{"cmd":"sensor","ax":0.02,"ay":-0.11,"az":0.98}\n`
- Board -> Phone: `{"event":"pong","board":"esp32","uptime_ms":12340}\n`

## 5. Honest Six-Stage Evidence Gates

`ChatMini` tracks these six gates independently and never promotes an earlier stage into a later one:

1. `spec_confirmed`
2. `scaffold_generated`
3. `static_audit_passed`
4. `devtools_ready`
5. `cli_preview_generated`
6. `real_phone_and_hardware_verified` (always `unverified` until tested on a real smartphone and real hardware)
