---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-troubleshooting
board_id: esp-mosaico-v1-2
section_id: troubleshooting
source_refs: [source-esp-mosaico-v1-2-official]
---
# 常见问题和排错

- **电脑没有端口** → 先换确认能传数据的 USB-C 线并按 POWER 键 → 重新扫描 USB 设备，确认板子已上电。[官方准备说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#required-hardware)
- **写入时连接失败** → 断电，按住 BOOT，再上电 → 看到 ROM 下载端口后再执行写入。[官方下载说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#hardware-notes)
- **屏幕初始化失败** → 先核对 CoreBoard 是 V1.2 → 使用 V1.2 的 LCD_RST GPIO44、LCD_SCL GPIO42 和内部 I2C0 映射。[V1.2 修订差异](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#hardware-revision-details)
- **外接 I2C 没有响应** → SDA 接 GPIO0、SCL 接 GPIO1，并确认 GPIO60 已拉低打开扩展电源 → 再扫描模块 EEPROM 地址 0x50 或 0x51。[外部 I2C 说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#external-i2c1-7-bit-addresses)
- **声音或扩展模块互相影响** → 检查是否使用右槽 GPIO49、GPIO52、GPIO54、GPIO37 或 GPIO40 → 这些脚和板载音频 I2S 复用。[右槽复用说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#module-interface)
- **ChatMaker 找不到可用编译入口** → 先检查是否安装并激活 ESP-IDF `esp32s31` 环境，或运行 `chatmaker-mosaico --action prepare-environment --dry-run` 查看缺失项与一次性准备指引；Arduino 托管 3.3.x 路线暂不支持 S31。[官方软件设置](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#software-setup)
- **Windows 编译报找不到 `<charconv>` 或 `bits/error_constants.h`** → 检查 `IDF_TOOLS_PATH` 是否落在过长的用户目录下 → 改用超短真实物理目录（如 `D:\et`，不用 symlink/junction/`subst`）重装并在每次激活 `export.ps1` 前设置 `IDF_TOOLS_PATH`。
- **上板后自动回退 `recovery`，coredump 报 `assert failed: xTaskDelayUntil tasks.c:1499`** → 默认 `CONFIG_FREERTOS_HZ=100`（1 tick = 10 ms），周期小于 10 ms 时 `pdMS_TO_TICKS()` 会归零触发断言 → 高于 100 Hz 的采样任务（如 400 Hz BMI270）改用硬件精度 `esp_timer` 配合 `xTaskNotifyGive`。
- **系统更新验收阶段崩溃回退，coredump 显示 `te_gpio_isr` 调用 `gpio_get_level`（`mcause=0x19`）** → `espressif/button` 抢先以 `ESP_INTR_FLAG_IRAM` 安装了全局 GPIO ISR，导致写 Flash 关闭 Cache 时 60 Hz AMOLED TE 引脚中断踩中 Flash 代码 → 在 `app_main()` 中确保先初始化显示与 GSP（`app_display_init` / `esp_gsp_esp_lcd_start`），再调用 `bsp_iot_button_create()`。
- **命令报 `USB devices are reserved`（`orphaned` 残留占锁）** → 先执行 `chatmaker-mosaico --action reconcile`（或 `python mosaico.py iris reconcile --device-id <id>`）释放旧 Gateway 占用，再在同一激活会话中连续执行状态查询与推送。
