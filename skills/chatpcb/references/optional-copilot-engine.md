# 可选扩展：配置外部高精度布线引擎（Copilot Engine）

`ChatPCB` 自带的 L1 零安装规划、L2 嘉立创 CLI 引导与三把独立验板工具开箱即用，**绝大多数课堂扩展板和 2 层主板无需配置任何外部工具**。

当你开始设计高密度 4 层主板、差分等长 USB/高速总线，或希望把“布局后 0-DRC 死磕精修布线”委托给支持长程无头迭代的专业编码代理时，可以通过本开放接口接入外部工具，同时不把任何个人密钥或本机绝对路径写进公开仓库。

## 1. 推荐配置软件

1. **OpenAI Codex CLI**（推荐版本 `@openai/codex >= 0.177.x`）：擅长长程无头执行 `lceda-pro` 脚本、导出焊盘坐标后做程序化 45° 手工布线与独立重开复检。
2. **Claude Code CLI**：擅长多文件原理图/规则审查与迭代排错协同。

## 2. 两种开源标准配置方式（任选其一）

通过 `chatmaker-pcb --request-json '{"action":"copilot-status"}'` 可随时检查当前环境是否已配置。

### 方式 A：直接通过环境变量指定调度命令

```powershell
$env:CHATMAKER_PCB_COPILOT_CMD = "python path/to/your_local_pcb_dispatcher.py"
```

### 方式 B：通过本地 JSON 配置文件接入（推荐团队/个人私有化维护）

在本地任意私有目录新建一份 JSON 配置（**切勿提交到公开 Git 仓库**），并将路径写入 `CHATMAKER_PCB_COPILOT_CONFIG`：

```json
{
  "engine_name": "local-codex-pcb-copilot",
  "command": ["python", "D:/your-private-workbench/dispatch_pcb.py"],
  "default_model": "<your-preferred-model>",
  "notes": "可在此文件所在本地目录维护你自己的立创常用器件表和模型偏好"
}
```

## 3. 安全提醒

- 切勿在配置文件或提示词中硬编码明文 API Key（优先使用外部 CLI 自身已登录的会话或系统环境变量）。
- 无论外接哪个高精度布线引擎跑完画板，最终都必须经过 `chatmaker-pcb` 的 `audit-gerber`、`audit-bom-cpl` 与 `order-preflight` 四步门禁独立复核。
