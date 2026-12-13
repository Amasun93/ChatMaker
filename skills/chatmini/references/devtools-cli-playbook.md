# 微信开发者工具命令行（CLI）协同指南

`ChatMini` 通过微信开发者工具自带的命令行入口与桌面客户端协作（Windows 为 `cli.bat` / `wechatidecli.cmd`，macOS 为 `wechatwebdevtools.app/Contents/MacOS/cli`）。

## 1. 先检查环境（只读）

```powershell
chatmaker-mini --request-json '{"action":"devtools-status"}'
```

- `ready: true`：已找到 `cli_path` 与桌面程序，可直接执行 `open` / `preview`。
- `ready: false`：向用户说明软件体积（约 200-230 MB）和作用，征求明确同意后再调用 `install-devtools`（`confirmed=true`），绝不静默安装。

## 2. 一键打开项目与导出手机预览二维码

```powershell
chatmaker-mini --request-json '{"action":"open","project_dir":"./my-mini"}'
chatmaker-mini --request-json '{"action":"preview","project_dir":"./my-mini","qr_output_path":"./preview-qr.png"}'
```

## 3. 常见报错排查

1. **提示服务端口未开启 / 连接失败**：先手动启动微信开发者工具并扫码登录，然后在顶部菜单【设置 → 安全设置】打开「服务端口」。
2. **提示需要登录**：在开发者工具右上角重新扫码登录微信。
3. **测试号无法打开真机蓝牙或报错 `touristappid`**：在 `project.config.json` 将 `appid` 从 `touristappid` 换成你自己的测试号 `wx...` AppID（切勿填 `gh_` 原始 ID）。
