---
schema_version: "1.0"
kind: knowledge-page
stable_id: esp-mosaico-v1-2-toolchains-and-upload
board_id: esp-mosaico-v1-2
section_id: toolchains-and-upload
source_refs: [source-esp-mosaico-v1-2-official]
---
# 工具链和写入

Vibe Mode 安全下载链是当前实机验证通过的首选开发路线：基于官方 `esp-mosaico-vibe` 工作区与固定版本 ESP-IDF v6.2（commit `7b9cc1ac79f8`，目标 `esp32s31`），通过 ChatMaker 封装入口 `chatmaker-mosaico --action upload --project <name>` 或底层 `python mosaico.py iris system-update --project projects/<name>` 推送，保留 `vibe_mode` 恢复分区并完成分区与启动健康校验。[官方软件设置和 BSP](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s31/esp-mosaico/user_guide.html#software-setup)

**首次配置 vs 后续日常开发差异**：首次配置属于一次性投入，需要拉取固定版本 ESP-IDF 与 24 个子模块并安装 `esp32s31` 工具链（国内可设 `IDF_GITHUB_ASSETS=dl.espressif.cn/github_assets` 加速）。工具链就绪后，后续日常改代码只需在原工程下增量编译并执行 `iris system-update`，实测约 30–50 秒即可完成重编、写入与校验，无需再次下载或重装工具链。

**Windows 短路径与分区红线**：在 Windows 上必须将 `IDF_TOOLS_PATH` 设为超短真实物理目录（例如 `D:\et`，不能使用 symlink、junction 或 `subst`），否则 GCC 展开 `picolibc.specs` 内置头文件路径会超过 Windows 260 字符 MAX_PATH 上限，触发 `<charconv>` 或 `bits/error_constants.h` 找不到。严禁在 Vibe Mode 下裸用 `idf.py flash` 或 `esptool write-flash`，避免误擦除 `vibe_mode` 恢复分区；首次覆盖任何出厂固件前应先完成备份。

Arduino-ESP32 的官方文档已列出 ESP32-S31，但 ChatMaker 当前固定的 Arduino 3.3.x 环境尚未包含 `esp32s31` 目标，暂不走托管 Arduino 编译入口。[Arduino-ESP32 支持列表](https://docs.espressif.com/projects/arduino-esp32/en/latest/getting_started.html)

准备工具时保存目标芯片、修订号和端口记录；资料核对、代码编译、安全上板、串口日志、实屏截图与实物交互效果须严格分开验证与记录。[新板卡验收流程](https://github.com/Amasun93/ChatMaker/blob/main/docs/contributing/board-research-workflow.md)
