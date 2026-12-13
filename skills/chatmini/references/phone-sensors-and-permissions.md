# 手机传感器与权限声明速查（Phone Sensors & Permissions）

微信小程序相比手机浏览器最大的优势之一，是官方开放了完善的硬件与传感器接口。下表列出常见能力在 `app.json` 与真机系统上的必查项：

| 能力 ID | 典型玩法 | 核心 API | 是否需要 `app.json` 声明 | 真机避坑提示 |
| --- | --- | --- | --- | --- |
| `ble_hardware` | 蓝牙直连 ESP32 / 遥控小车 | `wx.openBluetoothAdapter`、`wx.createBLEConnection` | 否（上线前需在后台填蓝牙隐私协议） | Android 必须同时打开手机「蓝牙」和「系统定位」开关；iOS 首次弹窗需允许微信使用蓝牙。 |
| `accelerometer` | 倾斜控舵机、摇一摇触发 | `wx.startAccelerometer`、`wx.onAccelerometerChange` | 否 | 离开页面务必在 `onUnload` 调用 `wx.stopAccelerometer` 省电。 |
| `gyroscope` | 旋转角速度、姿态体感 | `wx.startGyroscope`、`wx.onGyroscopeChange` | 否 | 少数低端安卓机无硬件陀螺仪，需监听 `fail` 回调做文字提示。 |
| `device_motion` | 欧拉角（俯仰/翻滚/偏航） | `wx.startDeviceMotionListening` | 否 | 比单用加速度计更平稳，适合控制云台和机械臂。 |
| `compass` | 电子指南针、户外定向 | `wx.startCompass` | 否 | 靠近电机或磁铁时数据会漂移，需提示远离强磁场。 |
| `camera_scan` | 扫二维码配网、拍照识物 | `wx.scanCode`、`<camera>` | 否（需用户授权 `scope.camera`） | 仅扫码推荐直接用 `wx.scanCode`，无需渲染复杂相机组件。 |
| `microphone_audio` | 录音采集、声音开关 | `wx.getRecorderManager` | 否（需用户授权 `scope.record`） | 模拟器录音体验有限，务必用真机实测格式与采样率。 |
| `location_gps` | 户外轨迹、经纬度打卡 | `wx.getLocation` | **是**（`permission.scope.userLocation` + `requiredPrivateInfos`） | 缺少任一项声明都会在真机直接报权限拒绝；`chatmaker-mini audit` 会自动检查。 |
| `nfc_tag` | 碰一碰读卡/写标签 | `wx.getNFCAdapter` | 否 | Android 支持最全；iOS 仅支持特定系统与 NDEF 读取。 |
| `haptics_device` | 按键短震、防息屏、读电量 | `wx.vibrateShort`、`wx.setKeepScreenOn`、`wx.getBatteryInfo` | 否 | 做硬件遥控器时强烈建议 `onLoad` 开启 `setKeepScreenOn(true)` 防锁屏断连。 |
| `lan_udp_ws` | 连 ESP32 AP 热点局域网通信 | `wx.createUDPSocket`、`wx.connectSocket` | 否 | UDP 适合局域网高速控制；真机走本地 HTTP/WS 调试需在开发者工具勾选不校验域名或在真机打开调试模式。 |
