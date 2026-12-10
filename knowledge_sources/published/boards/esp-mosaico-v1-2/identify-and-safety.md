---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-identify-and-safety
board_id: esp-mosaico-v1-2
section_id: identify-and-safety
source_refs: [source-esp-mosaico-v1-2-official]
---
# 识别型号和安全边界

先看主板丝印是否写着 CoreBoard V1.2，再确认底部 BaseBoard 已正确扣合。ESP-Mosaico 的芯片是 ESP32-S31，当前官方资料写的是 16 MB Flash 和 16 MB 片上 PSRAM。仅凭“ESP32”或 USB 串口名称不能确认这一块板。[官方规格和器件说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#contents-and-packaging)

接线按 3.3 V GPIO 处理。左右模块槽的 5V_IN、5V_OUT、VCC_3V3 和 GND 要按丝印使用，VCC_3V3 与 5V 输出只有在 GPIO60 拉低后才开启。不要把 5V 直接送进 GPIO。[电源和模块接口说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#power-supply-options)

首次写入可能需要按住 BOOT 再上电。下载时 USB 设备会进入 ROM 下载模式，程序重启后端口会暂时消失并重新出现。不要在端口消失期间反复打开旧端口。[官方烧录说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#hardware-notes)
