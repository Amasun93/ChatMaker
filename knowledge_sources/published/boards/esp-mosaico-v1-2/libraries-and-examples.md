---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-libraries-and-examples
board_id: esp-mosaico-v1-2
section_id: libraries-and-examples
source_refs: [source-esp-mosaico-v1-2-official]
---
# BSP、库和第一个例子

优先使用 Espressif 的 ESP-Mosaico BSP。它覆盖 LCD、触摸、音频、BMI270、BMM150、BQ27220、SPI NAND、模块资源和 USB 控制台。第一个可复制例子选 AI 按钮加振动反馈，再加入屏幕文字，便于把 GPIO 输入、GPIO 输出和板载显示分开排查。[ESP-Mosaico BSP](https://github.com/espressif/esp-bsp/tree/master/bsp/esp_mosaico)

屏幕使用 CO5300 QSPI，分辨率是 480×480。触摸控制器 CST9220 在内部 I2C0 上，地址为 0x5A。需要姿态或冲击采样时使用 BMI270（0x69，实测支持 400 Hz ±16G），磁场实验使用 BMM150（0x11 和 0x12）。实机已验证 `bsp_led_init` 在 V1.2 上返回 `ESP_ERR_NOT_SUPPORTED`，板载状态可视化应优先使用 480×480 GSP 屏幕配合 GPIO8 震动马达。[官方硬件参考](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#i2c-device-addresses)

BSP 示例（如 `rocket_blackbox` 双模式黑匣子工程）已完成 V1.2 实机编译、安全推送上板、BMI270 400 Hz 启动日志及 480×480 屏幕截图核验。课堂作品拆成按钮、屏幕、振动、触摸、姿态和声音六个小步骤，每一步单独保存并先初始化显示再绑定按键中断。[ESP-Mosaico 相关文档](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#related-documents)
