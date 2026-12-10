---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-web-and-protocol
board_id: esp-mosaico-v1-2
section_id: web-and-protocol
source_refs: [source-esp-mosaico-v1-2-official]
---
# USB、串口和网页通信

当前出厂固件会在 Windows 暴露 `ESP-Iris` console 和 data 两个 USB 串口接口。console 用于日志，data 用于工厂协议或数据流。板子进入 ROM 下载模式时会改成下载端口，应用重新启动后端口名称和数量可能变化。[官方 USB 和控制台说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#type-c-interface)

网页或电脑程序接板时先按插拔前后差异选择端口，再确认端口对应的是当前程序。不要把 COM 号写死到课堂材料中。下载成功后重新扫描端口，再打开新的应用端口观察串口标记。[官方烧录与监视流程](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#bsp-and-examples)

需要扩展通信时，左槽的 GPIO33/GPIO34 是 USB Serial/JTAG，右槽的 GPIO58/GPIO59 是 UART0。它们和板载 USB 控制台的关系要按所选 BSP 配置确认。[模块槽通信引脚](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#module-interface)
