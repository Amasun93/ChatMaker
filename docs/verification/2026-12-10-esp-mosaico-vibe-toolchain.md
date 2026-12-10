# ESP-Mosaico V1.2 Vibe 工具链与真机上板验收记录

日期：2026-12-10
板卡：`esp-mosaico-v1-2`（芯片 `ESP32-S31`，目标 `esp32s31`，硬件修订 V1.2）

## 1. 一次性的首次环境与后续增量路径

- **ESP-IDF 固定版本**：`7b9cc1ac79f865983f59bb8ff3ff43eb74ff1dbe`（ESP-IDF v6.2，24 个子模块）。
- **Vibe 工作区**：`esp-mosaico-vibe`（含 `esp-mosaico-bsp` 与 `esp-mosaico-utils` / `ESP-Iris`）。
- **首次 vs 日常区分**：首次需要拉取 ESP-IDF 源码仓库、同步子模块并安装 `esp32s31` 工具链，耗时主要来自网络与初次解包；装好后为一次性资产。后续日常修改固件通过 `chatmaker-mosaico --action upload --project <name>`（或 `python mosaico.py iris system-update`）增量编译推送，实测约 30–50 秒完成。

## 2. 实机排查并验证通过的三项根因

1. **Windows 260 字符 MAX_PATH 阻断**：
   - 将工具链放在默认用户目录下时，GCC 展开 `picolibc.specs` 内置 C++ 头文件路径超过 260 字符，触发 `<charconv>` / `bits/error_constants.h` 找不到（symlink、junction 或 `subst` 均会被 `lrealpath` 还原，无法绕过）。
   - 验证解法：将 `IDF_TOOLS_PATH` 设在超短真实物理目录（如 `D:\et`）重装并在激活 `export.ps1` 前设置，C++ `<charconv>` 冒烟测试返回码 `0`，全量工程 `2347/2347` 编译通过。
2. **高于 100 Hz 传感器采样任务断言崩溃**：
   - ESP-Mosaico 默认 `CONFIG_FREERTOS_HZ = 100`（1 tick = 10 ms），在 400 Hz 任务中直接调用 `xTaskDelayUntil(..., pdMS_TO_TICKS(2))` 会因 tick 归零触发 `assert failed: xTaskDelayUntil tasks.c:1499 (( xTimeIncrement > 0U ))` 并被 Crash 保护回退到 `recovery`。
   - 验证解法：改用 `esp_timer`（2500 us）配合 `xTaskNotifyGive` / `ulTaskNotifyTake` 驱动 400 Hz 采样循环。
3. **写 Flash 验收阶段 GPIO 中断冲突（coredump 解析）**：
   - 原初始化顺序中 `bsp_iot_button_create()` 早于显示初始化，导致 `espressif/button` 抢先以 `ESP_INTR_FLAG_IRAM` 安装全局 GPIO ISR 服务；`ota_accept` 写 Flash 关闭 Cache 期间，60 Hz AMOLED TE（GPIO43）中断内的 `te_gpio_isr` 调用位于 `.flash.text` 的 `gpio_get_level()` 触发 `mcause = 0x19` 崩溃。
   - 验证解法：在 `app_main()` 中将 `ui_bundle_open`、`app_display_init` 与 `esp_gsp_esp_lcd_start` 提前至 `bsp_iot_button_create()` 之前，全局 GPIO ISR 使用 `ESP_INTR_FLAG_LOWMED`，写 Flash 期间自动安全屏蔽。

## 3. 分阶段真机核验结果（实测项目：`rocket_blackbox`）

| 阶段 | 结论 | 可观测证据 |
| --- | --- | --- |
| 资料核对 | verified | 确认 CoreBoard V1.2 引脚与 `esp-mosaico-bsp`（V1.2 无板载 LED，`bsp_led_init` 返回 `ESP_ERR_NOT_SUPPORTED`） |
| 代码编译 | verified | `mosaico.py doctor` 返回 `ok: true`；生成 `rocket_blackbox-system-update.irisfw`（871,655 bytes） |
| 安全上板 | verified | `python mosaico.py iris system-update --project projects/rocket_blackbox` 返回 `succeeded 100.0%`，`validation: target firmware and system partitions are healthy`，保留 `vibe_mode` 恢复分区 |
| 设备状态 | verified | `iris device-status --json`：`ok: true`，`firmware_mode: "normal"`，`project_name: "rocket_blackbox"`，`crash_count: 0` |
| 启动串口日志 | verified | `iris logs --snapshot` 观测到 `S31-Mosaico: Hardware version: v1.2`、`cst9220` 触摸、`esp_gsp_esp_lcd: UI live: 1 scene(s), 480x480`、`S31-Mosaico-Sensor: BMI270 initialized: address=0x69`、`BMI270 started at 400Hz +-16G` 与 `Rocket Blackbox ready in HAND DEMO mode` |
| 实屏截图 | verified | `iris screenshot` 导出 480×480 PNG，画面显示 `CHATMAKER BLACKBOX` / `MODE: HAND DEMO` / `READY TO TEST` 与底部双按钮，无 R60 圆角裁切或文字溢出 |
| 物理动作交互 | unverified | 物理手甩冲击三色判灯、GPIO8 震动手感、CST9220 触屏点击与二楼实摔阈值标定待现场人工实操确认 |
