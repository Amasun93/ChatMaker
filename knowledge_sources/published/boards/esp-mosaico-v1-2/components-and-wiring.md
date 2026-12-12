---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-components-and-wiring
board_id: esp-mosaico-v1-2
section_id: components-and-wiring
source_refs: [source-esp-mosaico-v1-2-official]
---
# 板载器件和扩展接线

CoreBoard 上已经有 480×480 QSPI 屏幕、CST9220 系列触摸控制器、ES8311 音频编解码器、NS4150B 功放、麦克风、扬声器、BMI270、两个 BMM150、BQ27220 电量计、16 MB SPI NOR 和 1 Gbit SPI NAND。先用板载器件做实验，不需要额外把它们画成外接模块。[器件清单](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#description-of-components)

BaseBoard 左右各有一个 2×10P、2.54 mm 模块槽。两槽都提供外部 I2C1、电源和地，左槽还提供 USB Serial/JTAG，右槽还提供 UART0。右槽相对左槽旋转 180°，接模块时按槽位和丝印核对方向。[模块槽引脚表](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#module-interface)

需要扩展供电时先确认 GPIO60 的电源控制状态。外部 3.3 V rail 由独立 DCDC 产生，和 MCU 内部供电分开。任何外接模块都要共地，信号仍按 3.3 V 逻辑处理。[电源控制说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#dcdc-3-3-v-circuit)

结构与光学参考尺寸：官方整机外壳 STL 为 44.90 × 44.90 × 11.10 mm（树脂成品实测约 45.19 × 45.19 × 11.48 mm，做围框底座建议留 45.80 × 45.80 mm 配合弹性压筋）；2.16 寸 AMOLED 有效显示区 38.39 × 38.39 mm、触摸视窗 38.99 × 38.99 mm、表面亮度 700 cd/m²（50,000:1 对比度）。USB-C 与 POWER / BOOT 按键位于同一侧（合计宽约 37 mm），扬声器出音槽在对侧，左右 2×10P 扩展槽孔排距底面 2.23 mm 和 4.77 mm，官方电池底座双磁铁中心位于左右边缘内侧 ±18.92 mm。
