# ChatMini ↔ ChatDuino BLE 蓝牙通信契约

为保证手机微信小程序与 ESP32 / ESP32-S3 等带蓝牙的单片机零折腾互通，`ChatMini` 与 `ChatDuino` 默认采用 **Nordic UART Service (NUS)** 透传结构 + **UTF-8 JSON-Lines** 文本协议：

## 1. 固定 UUID 约定

- **Service UUID**: `6E400001-B5A3-F393-E0A9-E50E24DCCA9E`
- **RX 特征值（手机写入 → 板子接收）**: `6E400002-B5A3-F393-E0A9-E50E24DCCA9E`（`WRITE` / `WRITE_NR`）
- **TX 特征值（板子通知 → 手机接收）**: `6E400003-B5A3-F393-E0A9-E50E24DCCA9E`（`NOTIFY`）

## 2. 分包与帧格式（防截断）

- 每条指令以单行 JSON + 换行符 `\n` 结尾，例如：`{"cmd":"led","on":1}\n`。
- 手机蓝牙默认 ATT MTU 常见为 23 字节（有效负载 **20 字节**）。小程序 `utils/ble.js` 会自动把长 JSON 按 20 字节切片顺序写入，ESP32 端用 `rxBuffer` 拼接直到收到 `\n` 再解析整行，避免中英文或长指令被截断。

## 3. 标准示例指令

| 方向 | 示例 JSON 行 | 用途 |
| --- | --- | --- |
| 手机 → 板子 | `{"cmd":"ping"}\n` | 链路连通性测试 |
| 手机 → 板子 | `{"cmd":"led","on":1}\n` | 控制板载灯亮灭 |
| 手机 → 板子 | `{"cmd":"sensor","ax":0.02,"ay":-0.11,"az":0.98}\n` | 下发手机姿态/摇杆数据 |
| 板子 → 手机 | `{"event":"pong","uptime_ms":12340}\n` | 回传心跳/应答 |

## 4. 真机联合验收四步

1. 用 `$chatduino` 编译并烧录 `firmware/esp32_chatmini_ble.ino`（烧录前先确认串口和板型，首次刷写保留出厂备份）。
2. 在串口监视器确认输出 `ChatMini BLE ready: ChatMini-ESP32`。
3. 手机开启蓝牙（Android 同时开启系统定位），微信扫码打开小程序预览版，点击「扫描附近蓝牙设备」并连接 `ChatMini-ESP32`。
4. 点「发送 Ping」和「切换板载灯」，观察板载 LED 亮灭与小程序日志区收到 `{"event":"pong",...}` 回传。
