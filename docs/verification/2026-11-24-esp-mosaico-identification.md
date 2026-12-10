# ESP-Mosaico 实机识别记录

日期：2026-11-24

## 设备识别

目标板通过 USB-C 接入 Windows。电脑先出现两个应用端口，随后进入下载模式，再在复位后恢复为出厂应用端口。

| 阶段 | 观察结果 |
| --- | --- |
| 出厂应用 | COM7：`USB VID 303A PID 4002 MI_00`，设备描述 `ESP-Iris 0.2 console` |
| 出厂应用 | COM6：`USB VID 303A PID 4002 MI_02`，设备描述 `ESP-Iris 0.2 data` |
| 下载模式 | `VID 303A PID 0020`，esptool 识别为 `ESP32-S31`，芯片修订 v0.0 |
| 芯片信息 | Wi-Fi 6、Bluetooth 5.4、IEEE 802.15.4、双核加 LP Core、40 MHz 晶振 |
| 出厂数据流 | `mosaico_factory_test`、`esp-mosaico/v2`、`esp32s31`、`mosaico-retained-test-2m-v2` |

esptool 只执行了 `chip-id` 和 `flash-id` 读取。没有擦除 Flash，也没有写入用户固件。芯片握手后设备进入下载模式，esptool 完成复位，端口随后恢复为 COM6/COM7。COM 号随重连变化，不能写入板卡资料作为固定端口。

## 证据边界

这次识别确认了 ESP32-S31 和 ESP-Mosaico 出厂应用。出厂数据流中的 `/v2` 被记录为工厂协议字段，不把它直接当作 CoreBoard V1.2 的丝印版本。CoreBoard 版本仍需看主板丝印或照片确认。编译、写入、屏幕、触摸、音频、传感器和扩展模块效果尚未通过 ChatMaker 验证。

## 参考

- [ESP-Mosaico V1.2 官方指南](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html)
- [ESP32-S31 Arduino 支持列表](https://docs.espressif.com/projects/arduino-esp32/en/latest/getting_started.html)
