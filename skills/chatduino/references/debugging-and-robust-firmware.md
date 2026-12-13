# 嵌入式四步根因排错法与课堂稳健固件铁律

> 本参考蒸馏自开源系统化调试与验证方法论（`obra/superpowers` 的 *Systematic Debugging* 与 *Verification Before Completion*）及多轮青少年创客课堂实板排坑经验，用于在编译失败、烧录卡顿、串口无输出或现场断电重启时快速定位真因。

---

## 一、四步根因排错法则（严禁无证据盲改）

遇到编译报错、烧录失败或串口异常时，**禁止不看首条根因就盲目乱换库、乱改引脚或连试十次**；最多自动修复 2 轮，每轮必须严格走完以下 4 步：

1. **先抓首条真实错误分流（Triage the First Real Error）**
   - **缺库 / 头文件名不匹配**：检查 `packs/boards` 与受管工具链已装库，禁止凭记忆猜头文件大小写或冷门 API。
   - **引脚复用 / Strapping 冲突**：对照 `pins-and-electrical`（如 ESP32-S3 Flash `GPIO26-32`、Octal PSRAM `GPIO35-37`、UNO/Nano `A4/A5` 与 I2C 冲突、星核板 `P19/P20`）。
   - **AVR 内存 / Flash 溢出**：Nano/UNO 只有 2 KB SRAM，遇到中文大字库或长数组溢出时，立即切 `F("...")` 宏或缩小点阵缓冲（见 [oled-i2c-troubleshooting.md](oled-i2c-troubleshooting.md)）。
   - **串口被占用 / Bootloader 波特率错**：先关 `chatmaker-serial` 占用句柄，核对板型对应波特率（Uno 固定 115200、星辰板固定 115200、经典 Nano 先新 115200 后旧 57600）。
   - **上电瞬间重启 / 串口乱码**：重点排查舵机或大电流模块是否误接在主控 3.3V 或 USB 限流端口，导致电压跌落复位（`restart_loop_suspected`）。

2. **最小可复现隔离（Minimal Isolation）**
   - 当多传感器组合程序出问题时，先剥离其余外设，用 15~30 行最小程序单独验证问题模块（例如只测 I2C 扫描或单舵机扫角），确认接线与库版本正常后再合回主程序。

3. **单变量修改 + 实跑命令复验**
   - 每轮只改一个已定位的根因（例如只改冲突引脚或补全头文件），修改后**必须重新执行 `compile` / `compile-upload` 与 `chatmaker-serial` `expect` 命令**，拿到真实退出码与日志。

4. **诚实分层收口**
   - 严格区分：源码已生成 → `code_compiled` → `firmware_uploaded` → `serial_evidence` → `physical_effect_verified`。没有观察到真实串口回执或实物动作，绝不汇报成功。

---

## 二、课堂稳健固件五条铁律

生成完整的 `Arduino C++` 或硬件控制固件时，默认遵守以下五条课堂抗造规范：

1. **非阻塞 `millis()` 状态机替代长 `delay()`**
   - 凡涉及按键消抖、串口指令监听、屏幕刷新或舵机缓动，严禁在 `loop()` 里写 `delay(1000)` 以上阻塞延时；统一使用 `unsigned long now = millis(); if (now - lastTick >= interval)` 调度，保证按键随按随响、串口不断联。
2. **I2C 总线防锁死保护**
   - 学生在通电或晃动杜邦线时极易导致 OLED / 传感器短暂脱线卡死标准 `Wire` 库；在支持 `WIRE_HAS_TIMEOUT` 的 AVR 平台上默认加上：
     ```cpp
     #ifdef WIRE_HAS_TIMEOUT
       Wire.setWireTimeout(3000 /* us */, true /* reset_on_timeout */);
     #endif
     ```
3. **舵机与执行器安全上电初态**
   - 先调用 `servo.write(SAFE_HOME_ANGLE)` 预设安全角度，再调用 `servo.attach(PIN)`，避免舵机上电瞬间猛打 90°/0° 撞坏 3D 打印外壳；大电流舵机或 WS2812 灯带必须由 5V 主电源供电并与主控共地，严禁从 3.3V LDO 取电。
4. **串口自报家门（配合自动断言）**
   - 在 `setup()` 初始化串口后（`Serial.begin(115200); delay(200);`），清晰打印一行可读启动标记（如 `Serial.println(F("CHATMAKER_READY:NANO_SHIELD_V1"));`），方便用 `chatmaker-serial` 的 `expect` 动作验证程序确实跑起来且未发生复位死循环。
5. **AVR 内存节俭写法**
   - 常量提示文本一律包裹 `F("...")` 放入 Flash；循环中避免频繁拼接 `String` 对象造成堆碎片，优先使用定长 `char buf[64]` + `snprintf`。
