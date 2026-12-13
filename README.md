<p align="right">
  <a href="README_EN.md">English</a> · <b>简体中文</b>
</p>

<h1 align="center">ChatMaker</h1>

<p align="center">
  <b>让不懂专业开发的人，也能和 AI 一起做出有趣、好看、可以运行的作品。</b>
</p>

ChatMaker 是面向老师、学生和黑客松参与者的 AI 创作伙伴。用户说出想法、选择喜欢的方向并确认实际效果。ChatMaker 负责启发创意、设计方案、生成代码、调用工具和检查结果。

ChatMaker 是唯一入口。ChatDuino、ChatWeb、ChatGame、ChatCAD、ChatSim、ChatPCB 和 ChatMini 由它在内部调用并分别维护。

对话窗口就是创作环境。编译器、串口和浏览器在后台完成专业工作，学生可以直接让 ChatMaker 把程序下载到支持的板子上。

> 最新版本标签为 **v0.2.0-beta.6**。下文描述 GitHub `main` 上的源码，Gitee 自动同步主分支。各板卡的验证进度见下方状态表。

GitHub 主分支已支持按板准备工具、慢速自动换源和断点续传。学生描述接线后，ChatMaker 可以按板型检查已有引脚，保留安全可用的接法。首次联网准备、实板烧录与接线判断的步骤见 [WorkBuddy 复测说明](docs/verification/workbuddy-retest-download-sources.md)。

Apple 芯片和 Intel Mac 可从源码准备 Uno R3、经典 Nano、Mega 2560 和指定的 ESP32、C3、C6、S3 开发板，使用同一个 `chatmaker-hardware` 入口。安装与接板验证步骤见 [Mac 复测说明](docs/verification/workbuddy-retest-macos.md)。

想快速了解这次变化，请看面向普通用户的 [WHAT'S NEW](WHATS_NEW.md)。

微雪 **ESP32-S3-Touch-LCD-2.8 V1/V2** 可以独立准备工具、编译和下载。两版屏幕诊断和触摸计时器均已真实编译。实板烧录、触摸和断电重启待接板验收。[微雪验证记录](docs/verification/2026-11-10-waveshare-s3-independent-flow.md)

## 想让 ChatMaker 支持新板卡或模块？

板卡和模块适配由 ChatMaker 开发者统一维护。推荐新板时，给出准确型号或官方链接，再说一句想让学生做出的效果。有实物时可以附上正反面照片，方便核对版本。每块新板接入时会同步整理 Wiki 和课堂常见问题。[新板接入流程](docs/contributing/board-research-workflow.md)

- [提交 GitHub Issue](https://github.com/Amasun93/ChatMaker/issues/new)
- 微信号：`13621625854`（David），添加时备注 `chatmaker`

<a href="docs/assets/contact/wechat-david.jpg">
  <img src="docs/assets/contact/wechat-david.jpg" alt="作者微信二维码（David）" width="220">
</a>

## 从 GitHub 或 Gitee 安装当前 Beta

把下面这段话和仓库链接交给你正在使用的 AI 即可：

```text
请从这个 GitHub 仓库安装 ChatMaker Skill：
https://github.com/Amasun93/ChatMaker

普通安装只安装 ChatMaker 及其三个内部模块，不扫描 Codex/WorkBuddy，
也不安装额外工具服务。完成后使用 $chatmaker 作为唯一入口。
先让我直接使用纯生成能力；只有我要求编译、烧录、串口或真实渲染时，
再说明需要启用的本地能力。
```

国内访问 GitHub 较慢时，可把仓库链接替换为自动同步镜像：

```text
https://gitee.com/amasun93/ChatMaker
```

SkillHub、WorkBuddy、Codex 或其他支持 GitHub Skill 的宿主，均使用宿主自己的 Skill 安装入口。纯生成能力只读取 Skill 文件，不要求 Python、Mind+ 或 OpenSCAD。

需要本地工具时，ChatMaker 先用已经准备好的项目环境，其次用电脑上兼容的 Python。两者都用不了时，才准备项目内的便携 Python，优先用已校验的缓存和国内镜像。Windows 可以在源码目录查看准备计划并执行。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup_local_runtime.ps1 -CheckOnly
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup_local_runtime.ps1
```

第一次准备开发板时，只补齐所选型号需要的组件。ESP32 大组件优先使用乐鑫国内源，下载有进度，断线可续传，后续修改程序时复用已校验的工具。没有 Python 的 Windows x64 用户也可以从 [Gitee 发行版](https://gitee.com/amasun93/ChatMaker/releases) 下载独立环境包。micro:bit V2 需要 Node.js 时才增加 `-IncludeNode`。完整步骤见 [安装说明](docs/installation.md)。

## 它补上的能力

普通代码生成器通常从一条技术指令开始。小白用户更常见的起点是“我想让课堂有趣一点”“我有一块板子，不知道能做什么”。

ChatMaker 补上四件事。

| 能力 | ChatMaker 怎样处理 |
| --- | --- |
| 创意引导 | 想法模糊时每轮只问一两个问题，再提供两到三套经过筛选的方案 |
| 专业实现 | 把用户选择变成接线、程序、页面、编译、烧录和浏览器操作 |
| 渐进复杂度 | 小白默认看到最少选项，需要更多时才展开样式库和高级游乐场 |
| 真实验证 | 分开报告资料核对、代码编译、固件烧录、串口或浏览器结果和实物效果 |

## 七个创作伙伴

```text
ChatMaker
├─ ChatDuino   硬件、接线、固件、编译、烧录、串口
├─ ChatWeb     前端创作、课堂工具、设备界面、交互高质感组件与浏览器验证
├─ ChatGame    知识游戏化策划、六大玩法底盘、四套离线风格包与遥测闭环
├─ ChatCAD     参数建模、二维图纸、三维模型、预览与导出
├─ ChatSim     Arduino、ESP32、星核板的浏览器仿真和元件目录
├─ ChatPCB     电路规划、立创选料、独立验板与安全打样前置门禁
└─ ChatMini    微信小程序、手机传感器/权限调用与蓝牙 BLE 控硬件
```

### ChatMaker

理解用户想完成的作品，帮助整理目标并选择路线。需要软硬件协作时，它会先约定页面发送什么、设备返回什么，再让两个模块分别实现。

### ChatDuino

帮助用户识别板卡和模块，给出文字接线、完整程序和真实编译结果。Uno R3、经典 Nano、Mega 2560 和已适配的 ESP32 型号在 Windows x64 和 Mac 上可走独立工具链。星核板 v4.2.2、经典掌控板 V2.x 和 micro:bit V2 已有 Windows x64 独立路线。依赖 Mind+ 库的旧项目可继续使用对应的兼容入口。

默认接线长这样。

```text
【先断电】

1. 光敏模块 VCC → Nano 5V
2. 光敏模块 GND → Nano GND
3. 光敏模块 AO → Nano A0
4. Nano D6 → 330Ω 电阻 → LED 长脚
5. LED 短脚 → Nano GND

接好以后先检查 VCC 和 GND，再插 USB。
```

SVG 和其他图形接线不会默认生成。用户明确需要图片时才作为额外交付物，文字接线始终保留。

### ChatWeb

帮助用户选择 6 套大厂质感 Design DNA（`apple` / `linear` / `raycast` / `stripe` / `airbnb` / `oura`）与自托管微交互原语，制作课堂工具、创意页面和硬件控制界面。小白项目默认生成一个零外链、可直接双击打开的 HTML 文件；复杂项目才拆分文件。

### ChatGame

专职“把知识点变成真实可玩规则”的互动游戏设计师（与 `ChatWeb` 职责分离，并为未来 `Study Buddy` 预留 `postMessage` 学习遥测接口）。先用 6 道防退化关卡拦截“图文+ABCD选择题”假游戏，再按学科自动匹配 6 大可玩底盘（传送带分拣、电路/管路过载、力矩天平、节拍共振、因果卡牌、防线布防）与 4 套离线程序化 Canvas+WebAudio 风格包，生成即过零外链静态体检并暴露确定性 `window.__CM__` 验收接口。

### ChatCAD

先理解用户要固定什么板卡、准备用什么工艺，再从 ChatMaker Knowledge 读取清洗后的机械尺寸。3D 任务默认先讨论并确认任务卡，只有用户明确说“开始生成”才执行；随后优先推荐拓竹 MakerLab，直接返回可粘贴的 OpenSCAD 代码，不生成 STL、预览文件或截图。只有用户不使用 MakerLab，才生成左侧调参数、右侧即时查看的一页式预览实验室。当前 Alpha 支持 Nano、Uno、ESP32 DevKit V1 和星核板，也可生成参数化 DXF、SVG 和 STL。首张“设备与工艺卡”提供 LaserMaker 的黑色切透、红色描线、黄色浅雕、蓝色深雕规则，并将 3 mm 木板设为可调整的默认材料；真实功率和速度必须用具体设备与材料测试后再填写。

```text
帮我给 Arduino Uno 做一个安装底板，边缘留 6 mm，先生成预览实验室让我调整，确认后导出 DXF 和 OpenSCAD。
```

生成成功只代表文件可用，不代表真实孔位和外壳一定合适；第一次加工前仍要用实板试装。

完整的直接 Chat3D 参数化案例见 `examples/chatcad/starcore-smart-sensing-enclosure`：它包含星核板、OLED、超声波、温湿度模块、中文项目名称和可调侧边线束出口，不要求先经过 Chat2D。

### ChatMini

面向希望在微信里调动**手机传感器与系统权限**（低功耗蓝牙 BLE、加速度计、电子罗盘、扫码、相机、GPS、NFC、震动反馈等）的创客、黑客松参赛者和老师团队。弥补手机微信内置浏览器无法直接用网页蓝牙的短板，L1 阶段零安装即可生成原生微信小程序代码与静态体检；L2 经用户确认后可自动检测或安装微信开发者工具，并通过命令行拉起预览与手机扫码调试。BLE 蓝牙与 ESP32 配套模板见 [ESP32 蓝牙与手机传感器工作台](examples/chatmini/esp32-ble-sensor-hub/README.md)。

## 可以怎样使用

从一个清楚的需求开始。

```text
我有一块经典 Nano、光敏模块和 LED，想让天黑后自动亮灯。
```

也可以只有一个模糊方向。

```text
我想做一个能让课堂更有参与感的小工具，但还没有想好形式。
```

或者让网页和硬件一起工作。

```text
帮我设计一个适合手机操作的灯光控制页面，先给我三种视觉方向，
页面确认以后再和 ESP32 的控制程序连接。
```

## 设计哲学

> ChatMaker = 创作伙伴哲学 + 专业事实 + 可执行工具 + 验证证据

ChatMaker 先理解用户要创造什么，再选择合适的模块和工具。每一步结果都是下一步判断的证据。遇到阻碍时，它会根据实际结果调整路线，不在错误方法上反复重试。

Skill 负责告诉 AI 应该怎样判断、哪些技术事实不能猜、什么状态才算完成。容易出错和需要重复执行的动作交给脚本与运行工具。板卡、元器件、程序库、案例和视觉方案放在按需加载的知识包里。

这套结构让 AI 保留判断能力，同时在接线安全、端口选择、编译烧录和完成状态上受到明确约束。

先帮助用户跑通最小硬件作品，再按需加入显示屏、传感器、网页交互、激光切割盒子或 3D 打印外壳。UNIHIKER M10 Alpha 已能识别 M10/K10、生成完整 Python 项目并做 Python 3.7 源码检查，实板运行待验收。[V1.0 创作流程合同](https://github.com/Amasun93/ChatMaker/blob/main/docs/contracts/v1-creative-flow.md)

完整设计见 [ChatMaker 创作伙伴设计](https://github.com/Amasun93/ChatMaker/blob/main/docs/plans/2026-08-14-chatmaker-creative-partner-design.md)。

## 板卡知识怎样按需出现

板卡目录中每块板都有八节 Wiki，包括型号确认、接线、工具准备、例子和课堂常见问题。完整源码可查看正文。Core 带板卡记录、紧凑索引和当前案例，安装 Skill 也能直接读随包的板卡速查说明。[完整板卡 Wiki](https://github.com/Amasun93/ChatMaker/tree/main/knowledge_sources/published/boards) · [随 Skill 的速查](skills/chatduino/references/managed-board-quick-start.md)

完整源码中的 Wiki 可以直接读。对于已有官方签名包的板卡，`chatmaker-knowledge` 也可以读取已验证的包，或在满足签名和下载条件时按需取得。读板卡知识和实际准备编译工具各自独立。

```powershell
chatmaker-knowledge --request-json '{"action":"section","board_id":"arduino-nano-classic","consumer":"chatduino","section_id":"identify-and-safety"}'
chatmaker-pack status chatmaker-board-arduino-nano-classic-knowledge
chatmaker-pack update chatmaker-board-arduino-nano-classic-knowledge
chatmaker-pack rollback chatmaker-board-arduino-nano-classic-knowledge --version 1.0.0
```

本地实验资料可以放入独立 override 目录，并会明确显示 `provenance=local_override`；它不会伪装成官方内容。完整的缓存、离线、更新和回滚说明见 [安装说明](docs/installation.md)。

## 当前开发状态

| 范围 | 状态 | 已有证据 |
| --- | --- | --- |
| ChatMaker 单入口与内部模块 | 已验证 | ChatDuino、ChatWeb、ChatCAD、ChatSim 由 ChatMaker 调用 |
| ChatSim 浏览器仿真 | 1.0.1 | UNO R3 与 DOIT ESP32 旋钮调光、微雪 V2 触屏、星核板实验与三套元件库。[Arduino/ESP32 基础元件与复测](docs/verification/2026-11-19-chatsim-starter-libraries.md) · [星核板元件库](docs/verification/2026-11-19-chatsim-starcore-library.md) |
| ChatCAD V1 模式 | 开发版可用 | Chat2D 生成带可调指接榫的六面激光盒、底板拖拽孔位、四色图层、DXF/SVG 和组装预览；Chat3D 生成可旋转的打印外壳及 OpenSCAD/STL；真实试装待用户验证 |
| 创作伙伴对话规则 | 已写入 | 尚需独立前向测试 |
| 数据包和证据状态 | 已验证 | 自动测试与项目 doctor 通过 |
| ChatMaker 板卡 Wiki | 已登记板卡全覆盖 | 每块板有索引、八节 Wiki 和课堂排错。详情按板卡从源码或已发布的官方签名包读取。机械资料按板卡机械档案提供 |
| 主控板自动识别 | 软件流程已实现，待实板 | 本地 CLI 可读取芯片和固件标记；允许时先完整备份，再刷入临时探针并恢复。仍不确定时引导查看丝印或拍正反面照片；三种实体板尚待验收 |
| Nano Mind+ 编译和烧录迁移 | 部分验证 | 原 33 项行为测试已迁移；当前共有 12 个示例从 ChatMaker 路径真实编译；烧录等待有线 Nano |
| Uno R3、经典 Nano、Mega 2560 独立工具链 | 编译已验证 | `chatmaker-hardware` 可按板准备、编译和烧录；Mac 两种架构均已真实编译闪灯示例。板卡确认和实物效果由接板复测验证 |
| 经典掌控板 V2.x 独立 CLI | Beta P2.1 编译已验证 | Windows x64 可独立准备环境、doctor、编译、端口筛选、安全上传、复位和串口读取；中文静态状态页已真实编译。当前没有已确认实板，因此上传、串口、断电重启和 OLED 肉眼效果仍未验证。 |
| micro:bit V2 独立软件链 | Beta P2.2 软件门已验证 | 固定 MicroPython 2.1.1 与 `microbit-fs 0.10.0` 已真实生成代表案例 HEX；虚拟测试覆盖目标盘识别、安全写入和 `FAIL.TXT`。当前无实板，真实写盘、重新枚举、串口、断电和实体效果仍未验证。 |
<!-- starcore-evidence-summary:start -->
| 星核板独立 CLI | Beta P1 实测 | ChatMaker 管理的隔离工具链已完成准备、地震预警站编译、COM4 上传、硬复位和 115200 串口验证，不要求安装 Mind+ 应用。已有 Mind+ 1.8 或 2 仍可作为兼容后端。此前用户确认中文 OLED、防闪、蜂鸣器与 A/B 键均正常；本轮只重新验证了编译、上传和串口数据。 |
<!-- starcore-evidence-summary:end -->
| DOIT ESP32 DevKit V1 | 部分验证 | 官方 `esp32:esp32@3.3.11` 已安装；`prepare-environment` 真实 no-op 成功；`esp32:esp32:esp32doit-devkit-v1` 已通过 Blink 和 AP 案例真实编译；烧录、启动、串口、SoftAP、HTTP 和实体效果仍待实板 |
| 微雪 ESP32-S3-Touch-LCD-2.8 | 编译已验证 | V1/CST328 与 V2/CST3530 分开配置；屏幕诊断和触摸计时器共四组真实编译通过；工具缓存复用通过。实板烧录、串口、触摸、断电重启及 WorkBuddy 会话待验收。 |
| UNIHIKER M10 | Alpha 源码检查可用 | 官方页面已核对 M10 为 Debian/Python 路线、K10 为独立 MCU 路线；板卡记录、完整项目示例和本地项目检查 CLI 已接入，尚未同步到实板或验证屏幕/外设效果 |
| 常用模块、库和示例 | 继续扩充 | 35 种元器件、33 个配方已接入；完整自研硬件交接包的 23 项已进入同一目录，可用初学者中文名称检索并按证据状态生成指导或核对任务；已有编译、烧录和实物效果仍分别报告 |
| ESP32 AP 手机控制案例 | 部分验证 | `examples/chatweb/esp32-ap-control.html` 是唯一页面源，`chatmaker-web-embed` 生成 `examples/chatduino/esp32/ap-led-sensor/page_html.h`，固件用 `send_P` 和显式长度嵌入页面；浏览器模拟和固件真实编译已通过，硬件仍未验证 |
| ChatWeb 生成和本地预览 | 部分验证 | 一句话可自动获得空间玻璃课堂页、科幻模拟设备台或舞台闪光挑战；仍支持小游戏、ESP32 HTTP 页面和 Nano/Uno Web Serial 控制台，模拟预览不代表硬件已连接 |
| ChatWeb 小游戏 | Alpha 可试玩 | 新增 `mini-game` 路由和反应挑战、躲避收集、拖拽解谜三种单文件模板；默认离线、支持触控，复杂平台与节奏玩法保留为进阶方向 |
| 游戏动画实例 | 赤线拉力 | [下载单文件 HTML 后即可试玩](skills/chatweb/assets/switchback-rally.html)。键盘或触屏选线，在码头、采石场和跨海桥间切换镜头；[微雪 ESP32-S3 2.8 寸 V2 源码](examples/chatduino/waveshare-s3/v2-switchback-rally/v2-switchback-rally.ino)使用倾斜操控。 |
| 可执行路由与创意规划 | 已验证 | `chatmaker-route` 返回硬件、网页、组合或澄清路线；`chatmaker-web-plan` 在信息不足时只提问，在信息充分时给出 2–3 条精选方向 |
| 高级方向游乐场 | 显式启用 | 额外方向和 `chatmaker-web-playground` 仅在布尔 `advanced=true` / CLI `--advanced` 时开放 |
| 浏览器自动化 | 已验证 | Chromium 覆盖课堂页、模拟硬件页、ESP32 AP 模拟页和高级游乐场；检查主要交互、390 px 手机布局、至少 44 px 触控目标和零控制台错误 |
| 轻量 Skill 安装 | P0 干净断代 | 基础 Skill 不含 MCP 服务或双宿主扫描；普通安装只安装一个 ChatMaker 入口，执行层统一使用 `chatmaker-*` CLI |
| 串口运行诊断 | 已实现待更多硬件 | `chatmaker-serial` JSONL 会话通过自动测试；星核板实板串口已验证，Nano/Uno 真实日志仍待现场读取 |
| v0.1.0-rc1 发布候选 | 历史发布 | [GitHub 预发布](https://github.com/Amasun93/ChatMaker/releases/tag/v0.1.0-rc1)；保留其原始产物与当时验证记录 |
| v0.1.0-rc2 发布候选 | 已发布 | [GitHub 预发布](https://github.com/Amasun93/ChatMaker/releases/tag/v0.1.0-rc2)；rc1 继续保留，rc2 新增串口运行层 |
| v0.1.0-rc3 发布候选 | 已发布 | [GitHub 预发布](https://github.com/Amasun93/ChatMaker/releases/tag/v0.1.0-rc3)；包含 12 种模块、11 个配方、10 个编译示例和中文资料目录入口 |
| v0.1.0-rc4 发布候选 | 已发布 | [GitHub 预发布](https://github.com/Amasun93/ChatMaker/releases/tag/v0.1.0-rc4)；新增独立 Uno 适配器、12 个配方、11 个 AVR 编译示例和 18 个 WorkBuddy 工具 |
| 不依赖 Mind+ 应用的星核板环境 | Beta P1 已验证 | ChatMaker 隔离工具链已完成固定下载校验、地震预警站编译、COM4 上传、硬复位与 115200 串口回读；当前自动准备限 Windows x64 |

## 项目结构

```text
skills/       四个创作伙伴的判断方式与工作流程
runtime/      编译、烧录、串口、网页与 CAD 生成等确定性工具
packs/        板卡、模块、案例和视觉方案知识包
examples/     经过验证的完整作品
tests/        自动测试和行为契约
docs/         设计、路线和贡献说明
```

`ChatMaker-Core-<version>.zip` 只包含运行所需部分，不包含上面源码树中的 `tests/`、`knowledge_sources/`、`distribution/` 可选成品或开发缓存。

## 路线

当前按 P0 到 P4 管理：P0 精简与证据归一化已完成；P1 星核板独立 CLI 已完成 Windows x64 最小闭环；P2.1 经典掌控板 V2.x 已完成独立编译链并停在实板证据门，P2.2 micro:bit V2 已完成环境、源码、HEX和虚拟下载链并停在实板证据门；P3 再打通 SkillHub 自动部署、版本更新和 Beta 反馈闭环；P4 收口稳定版。

每完成一个阶段，先根据体验者反馈调整下一阶段范围。详见 [ChatMaker Beta 路线图](docs/roadmap.md)。

## License

Apache-2.0
