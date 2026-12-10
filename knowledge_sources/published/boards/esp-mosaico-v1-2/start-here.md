---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-start-here
board_id: esp-mosaico-v1-2
section_id: start-here
source_refs: [source-esp-mosaico-v1-2-official]
---
# ESP-Mosaico 从这里开始

这块板在 ChatMaker 中登记为 `esp-mosaico-v1-2`。它由 CoreBoard 和 BaseBoard 组成，主控是 ESP32-S31，板载 480×480 触摸屏、音频、六轴 IMU、两个磁力计、NAND 和左右两个 2×10P 模块槽。适合做带屏幕反馈、按键交互、姿态感知或声音反馈的作品。[官方 ESP-Mosaico V1.2 指南](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html)

第一次接电脑只需要一根数据线。先记录 CoreBoard 丝印版本，再观察 USB 端口和出厂串口；工程推送推荐走 Vibe Mode 安全双态工作流——按住侧边 AI 键（GPIO7）上电即可进入或随时退回 `vibe-mode` 恢复态，再通过 `chatmaker-mosaico`（或 `mosaico.py iris system-update`）安全更新正常应用并做状态/截图/日志验收。第一个课堂例子建议做“按下 AI 按钮或摇晃机身，屏幕改变并带一次振动”，注意显示初始化必须在按键之前。编译、写入、日志、截图与物理交互效果分开记录。[官方 BSP 说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#bsp-and-examples)

V1.2 和 V1.0 的显示脚、指示灯、I2C 组织方式不同。板上若不是 V1.2，应切换到对应资料，不要直接套用本页。[硬件修订说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#hardware-revision-details)
