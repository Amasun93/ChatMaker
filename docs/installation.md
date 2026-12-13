# ChatMaker 安装与升级说明

0.2.0-beta.6 的源码复测请先读 [WorkBuddy 固定版本复测说明](verification/workbuddy-retest-0.2.0-beta.6.md)，使用明确的 checkout 和 runtime 路径。本轮源码入口已升级；不要用旧 Release 附件替代该版本。

## 普通学生：只安装一个 Skill

在 WorkBuddy、Codex、SkillHub 或其他支持 GitHub Skill 的应用中，使用应用自己的 Skill 安装入口安装：

```text
https://github.com/Amasun93/ChatMaker
```

安装完成后只使用 `$chatmaker`。ChatDuino、ChatWeb、ChatCAD 是 ChatMaker 内部的三个专业模块，不是另外三个需要学生安装或配置的入口。

纯生成能力可以直接使用，包括创意引导、网页代码、硬件接线与程序草稿、OpenSCAD 代码。普通安装不会扫描 Codex、WorkBuddy 或其他 AI 应用，也不会安装额外的工具服务。

## 从旧版做一次干净升级

旧版曾经注册过 ChatMaker MCP 的用户，建议按下面顺序做一次断代升级：

老师在公屏上可以直接说：

```text
WorkBuddy，帮我把旧 ChatMaker 升级到 GitHub 正式仓库的最新版。
只清理旧 ChatMaker Skill 和它自己的旧 MCP，别动学生项目、Mind+ 和其他 Skill；
删除前先告诉我准备删什么，等我确认。重启后重新安装，
最后检查只有一个 ChatMaker，并且能找到 23 项星核版自研硬件。
```

如果需要给学生看仓库地址，再补充一行：`https://github.com/Amasun93/ChatMaker`。

1. 在 WorkBuddy 的 MCP 设置中删除旧的 `chatmaker` 项；如果 `arduino-nano-mindplus` 明确指向旧 ChatMaker 服务，也一并删除。
2. 退出并重新启动 WorkBuddy。
3. 删除旧 ChatMaker Skill，再通过原生 Skill 安装入口安装新版。
4. 确认顶层只显示一个 ChatMaker 入口。

源码用户可以先预览再清理一个明确的配置文件。脚本不会搜索任何宿主，也不会删除名称相同但命令不属于旧 ChatMaker 的第三方服务：

```powershell
python scripts/cleanup_legacy_mcp.py --config "$env:USERPROFILE\.workbuddy\.mcp.json" --dry-run
python scripts/cleanup_legacy_mcp.py --config "$env:USERPROFILE\.workbuddy\.mcp.json"
```

如果 WorkBuddy 显示的配置路径不同，把 `--config` 后面的路径换成设置页显示的实际路径。执行清理时会先在原目录生成带时间戳的备份。

## 需要编译、烧录、串口或真实渲染时

本地工具优先复用当前项目的 ChatMaker 环境。首次准备时，源码安装会尝试用电脑已有的兼容 CPython 3.11 或更高版本创建项目内环境。缺少 Python、版本不合适或创建环境失败时，才会复用或下载项目内的便携 Python。Windows 预编译 Core wheelhouse 使用 CPython 3.11 x64。

macOS 的 Arduino AVR 和 ESP32 项目可从源码目录运行 `bash scripts/setup_local_runtime.sh`，再使用 `.chatmaker-runtime/bin/chatmaker-hardware`。macOS 12 及以上可按 Apple 芯片或 Intel 自动准备对应的便携包。Apple 芯片的 Mac 仍需要 Rosetta 来运行 Arduino 的 Intel 辅助工具。板型、版本预检和烧录步骤见 [WorkBuddy 的 Mac 复测说明](verification/workbuddy-retest-macos.md)。

Windows 在源码目录执行以下命令。第一条可以查看准备计划，第二条执行准备。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup_local_runtime.ps1 -CheckOnly
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup_local_runtime.ps1
```

micro:bit V2 的 HEX 打包确实需要 Node.js；只有这条路线才增加：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup_local_runtime.ps1 -IncludeNode
```

脚本使用 `runtime/chatmaker/installers/runtime_sources.json` 中的固定清单：便携 CPython 3.11.10 和 Node.js 22.22.0 优先从 npmmirror 下载，Python 包优先使用阿里云 PyPI、失败后使用清华镜像，npm 优先使用 npmmirror；Python/Node 归档固定版本、大小和 SHA-256，并保留上游与许可证说明，最终才回退到清单内的官方地址。不得让 AI 临时搜索“最新版”、博客附件、网盘或未经审查的 GitHub 加速地址。

学校或机构已有自己的 Gitee、OSS、COS 镜像时，可以只为当前命令设置 `CHATMAKER_DOWNLOAD_MIRROR_BASE`。该地址必须使用 HTTPS，文件名必须与清单一致；自有镜像不会绕过大小和 SHA-256 校验。

面向没有 Python 的 Windows x64 小白，还可以使用版本化的 `ChatMaker-Environment-<version>-windows-amd64.zip`。这个独立环境包包含离线 ChatMaker Core wheelhouse 和固定的便携 Python，不包含可选 Node.js。解压后在目标项目目录运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <环境包目录>\install.ps1 -ProjectRoot <项目目录>
```

安装器仍把运行时放在 `<项目目录>\.chatmaker-runtime`，先检查电脑现有 Python，再使用包内缓存；不会修改全局 PATH 或 AI 宿主配置。环境 ZIP、外部 manifest 和 `.sha256` 应作为 Release 附件发布，不要提交进 Git 历史。

`chatmaker-install local` 只读检查操作系统、Python、终端、浏览器、串口、Mind+ 和 Arduino CLI。它不读取或写入 AI 宿主配置，返回值包含 `host_scan_performed=false`。

已具备独立工具链的项目使用 `chatmaker-hardware --request-file project.json`（或通过标准输入使用 `--request-json -`）：按准确板型复用环境，缺少时准备一次，再继续编译和下载。请求包含 `board_id`、`sketch` 或完整 `code`，以及该板必要的身份信息；可提供 `expected_serial_marker` 读取运行证据。AI 负责构造这些字段，学生只需描述效果、确认实物并接板。没有 Mind+ 不应阻止这一流程。

首次准备 Arduino、星核板或 ESP32 时，让 AI 先核对板上型号，再执行对应的环境准备。Uno R3 和 ESP32 可用 `--dry-run` 查看所需组件和待下载量。`--progress human` 显示下载进度，能够读取事件的宿主可用 `--progress jsonl`。星核板会显示编译器、烧录工具、库和字库的准备阶段。后续修改程序继续使用已核验的环境。

常用入口如下。

```powershell
chatmaker-hardware --board-id arduino-uno-r3 --action prepare-environment --dry-run
chatmaker-hardware --board-id idmc-0001-starcore-v4-2-2 --action prepare-environment
chatmaker-hardware --board-id esp32-devkit-v1 --action doctor
chatmaker-mpython --request-json '{"action":"doctor"}'
chatmaker-unihiker --request-json '{"action":"check_project","project":"<project-folder>"}'
chatmaker-serial
chatmaker-cad --request-json '{"action":"openscad-status"}'
chatmaker-pcb --request-json '{"action":"eda-status"}'
```

AI 工作区如果具备本地命令执行能力，就直接调用这些 CLI；不再维护第二套 MCP 调用名称。

## 自动选择板卡工具下载源

ChatMaker 先检查已有环境，再按组件尝试已配置的学校镜像、厂商国内源和官方直连。下载不通、文件不存在，或按实际速度估计还要等很久时，自动试下一个来源。同一次准备中，连不上的域名会暂时排到后面。同一个文件可从已收到的位置继续下载，使用前核对文件大小和 SHA-256。备用地址也不可用时，可继续已经在传输的来源。

首次准备普通 Arduino 环境优先使用已验证的 Arduino CLI 1.6.0。普通 ESP32、S3、C3、C6 优先使用 Espressif 3.3.12 核心和配套 SDK。已有可用环境直接复用，缺少新版或新版下载缓慢时可选清单内的兼容版。官方发布新版本后，由 ChatMaker 维护者验证编译和下载兼容性，再更新清单。

维护者可以将清单中的原始工具归档作为 GitHub Release、Gitee Release 或学校 HTTPS 镜像的附件，文件名与清单一致。用 `CHATMAKER_DOWNLOAD_MIRROR_BASE` 配置附件所在的目录后，ChatMaker 会逐个下载缺少的组件。配置 Gitee Release 下载目录后，严格国内模式也允许其附件服务器 `foruda.gitee.com`。发布者应保留上游许可和对应源码信息，厂商板卡包通过登记的官方地址取得。

### 维护者导入或导出本地缓存

在已准备好工具的 Windows x64 电脑上，可用下列命令导出 Uno R3、经典 Nano 和 Mega 2560 共用的工具缓存。`--bundle` 指定 ZIP 文件路径。

```powershell
$python = '.\.chatmaker-runtime\venv\Scripts\python.exe'
& $python -m chatmaker.hardware.arduino_cache_bundle export --profile avr --bundle .\ChatMaker-AVR-Cache.zip
```

将 ZIP 拷到需要配置的电脑，再从同版本源码准备好的 ChatMaker 运行环境中执行。导入会逐个核对压缩包中的工具并写入项目缓存，然后用原来的命令安装。

```powershell
$python = '.\.chatmaker-runtime\venv\Scripts\python.exe'
& $python -m chatmaker.hardware.arduino_cache_bundle import --profile avr --bundle .\ChatMaker-AVR-Cache.zip
& .\.chatmaker-runtime\bin\chatmaker-hardware.cmd --board-id arduino-uno-r3 --action prepare-environment --download-policy domestic-only
```

缓存 ZIP 包含固定工具的原始归档，适用于同一系统架构以及清单中的对应版本。导入前先准备 ChatMaker 的 Python 环境。

## Mind+ 版本策略

- 星核板 v4.2.2 在 Windows x64 上可由 ChatMaker 自己准备环境。板卡核心、编译器、库和字库从厂商公开地址取得，Arduino 辅助工具通过学校镜像或 Arduino 官方源取得。严格国内模式使用已校验的本地工具和配置的国内来源。Mac 独立环境待适配。
- 经典掌控板 V2.x：Windows x64 首选 `chatmaker-mpython` 独立链；已有 Mind+ 1.8.x 或 2.x 仍可作为兼容后端。
- 掌控板 3.0：已有 `chatmaker-mpython-v3` 独立准备和编译路线；实板证据独立报告。
- 微雪 ESP32-S3-Touch-LCD-2.8 的 V1 和 V2 用同一专用板型入口，按背面标识传入版本。两版示例均已真实编译。
- 经典 Nano、Uno R3、Mega 2560 可用 ChatMaker 管理的 Arduino AVR 工具链。Windows 上依赖 Mind+ 库的旧项目可继续使用对应的兼容入口。
- 两个 Mind+ 版本都可用时优先 2.x；已有一个可用版本时，不要求学生再下载另一个。
- 其他板卡按各自的验证记录判断，不能直接套用星核板结论。

星核板 Mind+ 2.x 的已验证配置为：

```text
Arduino CLI: E:\Mind+2\applications\deps\mind-link\tool\arduino-cli.exe
Config: C:\Users\asus\AppData\Local\mind+\Arduino\arduino-cli.yaml
FQBN: mindplus:esp32:mpython:FlashMode=dio,FlashFreq=80,UploadSpeed=1500000,DebugLevel=none
```

Mind+ 1.8.x 回退目标为：

```text
dfrobot:mpython:mpython:FlashMode=dio,FlashFreq=80,UploadSpeed=1500000,DebugLevel=none
```

## 可选择的运行环境位置

小白环境脚本和受信任的 Core bootstrap 都默认把运行环境放在当前项目的隐藏目录：

```text
<项目目录>\.chatmaker-runtime\
```

未来重新发布签名离线 Core 后，也可以显式选择其他磁盘或目录。下面的 `<version>` 应替换为该 Release 页面显示的真实版本；当前 Beta 用户请直接从 GitHub `main` 安装：

```powershell
Get-FileHash .\ChatMaker-Core-<version>-windows-amd64.zip -Algorithm SHA256
Get-Content .\ChatMaker-Core-<version>-windows-amd64.zip.sha256
python .\trusted-bootstrap\bootstrap.py `
  --archive .\ChatMaker-Core-<version>-windows-amd64.zip `
  --checksum .\ChatMaker-Core-<version>-windows-amd64.zip.sha256 `
  --release-manifest .\ChatMaker-Core-<version>-windows-amd64.zip.manifest.json `
  --release-signature .\ChatMaker-Core-<version>-windows-amd64.zip.manifest.json.sig.json `
  --project-root . `
  --install-root E:\ChatMakerRuntime
```

bootstrap 会在用户目录保存轻量位置记录 `.chatmaker-location.json`，其中不含程序主体、密码或密钥。

- 项目被移动后：在新项目目录重新运行环境脚本或 bootstrap，重建包含绝对路径的 venv；不要直接把旧 venv 当成便携环境。
- 项目被移动但隐藏目录没有一起移动：在新项目目录重新运行环境脚本或 bootstrap，重建环境并刷新位置记录。
- 项目或运行目录被删除：重新取得已验证的发布文件，再运行 bootstrap；不要依赖已经失效的位置记录猜测文件仍然存在。

便携 Python 和 Node.js 不提交进 Git 历史，而是按固定清单下载到项目目录；第三方包的版本、来源、大小、SHA-256 和许可证仍应随发布记录保留。OpenSCAD 和大型板卡工具链继续按真实功能需要单独准备。

## OpenSCAD 与嘉立创 EDA 专业版（可选桌面伴侣工具维护清单）

生成 OpenSCAD 代码或 L1 零安装电路方案不要求安装桌面软件；需要本地真实渲染 STL 或输出 `.eprj3`/Gerber 打样文件时才需要对应工具。二者的官方下载入口、最低兼容版本与安装指引统一登记在 `runtime/chatmaker/installers/runtime_sources.json` 的 `desktop_tools` 节点中：

- **OpenSCAD**（`desktop_tools.openscad`）：检查命令 `chatmaker-cad --request-json '{"action":"openscad-status"}'`；自动安装须先取得用户明确同意，随后才可运行：

```powershell
chatmaker-cad --request-json '{"action":"openscad-prepare","allow_install":true}'
```

当前 OpenSCAD 仍使用官方 WinGet 包 `OpenSCAD.OpenSCAD`；最小 Python 运行包已经改为项目内、国内镜像优先。便携 OpenSCAD 仍是后续独立任务；安装 OpenSCAD 只能解决“缺少渲染器”，不能修复几何代码本身的错误。

- **嘉立创 EDA 专业版**（`desktop_tools.lceda_pro`）：只读检测命令 `chatmaker-pcb --request-json '{"action":"eda-status"}'`（要求 `>= 4.1.70`）。国内本土官网 CDN 直连，安装包约 200~400 MB、常规宽带下载很快；首次启动选**半离线模式（`HALF_OFFLINE`）**即可免登录在本地画板、查 DRC 和导出制造文件（仅最后打开在线下单页时才需登录账号）。未安装时不静默下载，先显式询问用户是否需要安装，并附官方下载入口与 3 步安装指引。
- **微信开发者工具**（`desktop_tools.wechat_devtools`）：只读检测命令 `chatmaker-mini --request-json '{"action":"devtools-status"}'`。未安装时不静默下载，先向用户说明约 200~230 MB 的腾讯官方包并征求同意后，才通过 `install-devtools`（`confirmed=true`）安装；登录后需开启【设置 → 安全设置 → 服务端口】以供命令行拉起预览。

## 检查和更新 ChatMaker

会话第一次使用 ChatMaker 时，它会尝试后台检查更新，教学和项目操作可以立即开始。发现新版时，ChatMaker 会结合更新内容和手头任务给建议。新版能解决当前卡点时，会说明原因并建议现在更新。课堂正在进行、项目能继续，或者新版可能要重装依赖或重新准备板卡工具时，通常建议做完再更新。只改文档时可以继续上课。用户同意后，ChatMaker 才会执行更新。检查结果会暂存，减少重复查询。

对 `$chatmaker` 说「检查更新」，可以马上核对实际加载的 Skill 和本地工具。ChatMaker 先查询 GitHub 主分支，访问失败时查 Gitee 镜像，并给出实际来源、版本、提交和更新日志。即使版本号相同，也会比较提交和实际文件。只想看本地版本时，可以说「离线自检」。

说「更新 ChatMaker」即可执行更新。从 Git 主分支使用的源码可以直接更新，已有改动会受到保护。通过 WorkBuddy 或 Codex 安装的 Skill 副本由对应应用的更新入口处理。完成后重新加载 ChatMaker，再做一次自检，确认 Demo 会使用这次更新的文件。

GitHub Actions 到 SkillHub 的自动发布、ChatMaker 自有 Gitee/OSS 制品仓库仍是后续发布任务；当前环境清单已经支持通过 `CHATMAKER_DOWNLOAD_MIRROR_BASE` 接入该自有镜像。

## 无 MCP 的星核板代表路径

首次使用星核板本地执行时，Windows x64 可以先准备 ChatMaker 自己管理的隔离工具链：

```powershell
chatmaker-starcore --request-json '{"action":"prepare-environment"}'
```

该动作会联网下载并校验固定版本，不安装或启动 Mind+ 应用，也不写入 Mind+ 的目录。已有 Mind+ 1.8 或 2 仍可作为兼容后端。

只做环境检查和真实编译：

```powershell
python scripts/verify_no_mcp_starcore.py
```

在板卡身份、端口和固件覆盖都已确认安全时，才增加上传与串口：

```powershell
python scripts/verify_no_mcp_starcore.py `
  --upload `
  --port COM4 `
  --serial-marker STARCORE_SELF_TEST_READY
```

脚本直接调用 `chatmaker.hardware.starcore` 和 `chatmaker.hardware.serial_monitor`。这证明本地脚本本身能完成相应动作；某个 AI 应用能否触发它，取决于该应用是否允许执行本地命令。

## 证据边界

环境发现、源码生成、编译、上传、复位、串口、浏览器交互和实体效果分别记录。命令退出码不能自动升级为实物效果。

## 经典掌控板 V2.x 独立链（Windows x64）

```powershell
chatmaker-mpython --request-json '{"action":"prepare-environment"}'
chatmaker-mpython --request-json '{"action":"doctor"}'
chatmaker-mpython --request-json '{"action":"compile","sketch":"examples/chatduino/mpython-classic-v2x/chinese-status"}'
```

上传或复位前必须确认实物确实是经典掌控板 V2.x，并明确设置 `board_confirmed=true`。串口可通过 `serial-read` 做一次读取，也可使用 `chatmaker-serial` 的持久 JSONL 会话。当前中文状态页已完成独立链编译；由于没有已确认的经典掌控板实物，上传、复位后启动、串口、断电重启和 OLED 肉眼效果仍未验证。

<!-- starcore-install-evidence:start -->
星核板首选 ChatMaker 管理的独立 CLI，不要求安装 Mind+ 应用。首次执行 `chatmaker-starcore --request-json '{"action":"prepare-environment"}'` 会在 ChatMaker 自己的目录中下载并校验固定 Arduino CLI、`mindplus:esp32@0.0.1` 核心、六个 mPython/OLED 库，以及 Mind+ 国内官方设备包中的中文字库。上传前会检查 Flash `0x400000` 的 `GUIX` 标记，只在缺失时写入字库。已有 Mind+ 1.8 或 2 仍可作为兼容后端。

独立链路已用桌面地震预警站完成编译、COM4 上传、硬复位和 115200 串口验证。此前用户确认中文 OLED、防闪、蜂鸣器、A/B 键和预警效果正常；本轮没有重新做肉眼或听觉验收。CAN、断电重启和其他模块继续分别验收。
<!-- starcore-install-evidence:end -->
