---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-pins-and-electrical
board_id: esp-mosaico-v1-2
section_id: pins-and-electrical
source_refs: [source-esp-mosaico-v1-2-official]
---
# 引脚和电气规则

内部 I2C0 使用 GPIO56 SDA 和 GPIO3 SCL，连接触摸、音频编解码器、BMI270、两个 BMM150 与电池计量芯片。外部模块槽的 I2C1 使用 GPIO0 SDA 和 GPIO1 SCL。需要外接 I2C 模块时优先走 GPIO0/GPIO1，不要占用内部总线。[V1.2 I2C 地址和引脚表](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#i2c-device-addresses)

板载 AI 按钮是 GPIO7，低电平有效。振动马达由 GPIO8 控制，高电平有效。GPIO42、GPIO44、GPIO50、GPIO51、GPIO9、GPIO35、GPIO36 由 QSPI 屏幕使用，GPIO20 至 GPIO25 由 SPI NAND 使用。[主控引脚分配](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#mcu-and-pin-assignment)

左槽 H2 的 USB Serial/JTAG 是 GPIO33 D− 和 GPIO34 D+。右槽提供 GPIO58 TX0 和 GPIO59 RX0。右槽的 GPIO49、GPIO52、GPIO54、GPIO37、GPIO40 与板载音频 I2S 复用，作品需要声音时不要把这些脚作为普通扩展 IO。[左右模块槽定义](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#module-interface)
