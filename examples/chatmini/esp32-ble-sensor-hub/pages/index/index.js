const sensors = require('../../utils/sensors');
const ble = require('../../utils/ble');

Page({
  data: {
    hasBle: true,
    hasMotion: true,
    hasCompass: true,
    hasScan: true,
    hasLocation: false,
    scanning: false,
    bleConnected: false,
    ledOn: false,
    devices: [],
    bleLog: '',
    sensorActive: false,
    accelText: '未开启',
    compassText: '未开启',
    toolResult: '',
  },

  onLoad() {
    sensors.setKeepAwake(true);
  },

  onUnload() {
    if (this.data.sensorActive) {
      sensors.stopAccelerometer();
      if (this.data.hasCompass) sensors.stopCompass();
    }
    if (this.data.scanning && typeof ble !== 'undefined') {
      ble.stopScan();
    }
  },

  onToggleSensors() {
    if (this.data.sensorActive) {
      sensors.stopAccelerometer();
      if (this.data.hasCompass) sensors.stopCompass();
      this.setData({ sensorActive: false });
      return;
    }
    sensors.startAccelerometer((res) => {
      this.setData({
        accelText: `${res.x.toFixed(2)} / ${res.y.toFixed(2)} / ${res.z.toFixed(2)}`,
      });
    });
    if (this.data.hasCompass) {
      sensors.startCompass((res) => {
        this.setData({ compassText: `${Math.round(res.direction)}°` });
      });
    }
    this.setData({ sensorActive: true });
  },

  onVibrate() {
    sensors.tapFeedback();
    this.setData({ toolResult: '已触发手机短震动反馈' });
  },

  onScanCode() {
    sensors.scanQrCode()
      .then((res) => {
        sensors.tapFeedback();
        this.setData({ toolResult: `扫码内容: ${res.result}` });
      })
      .catch((err) => {
        this.setData({ toolResult: `扫码取消或失败: ${err.errMsg || err}` });
      });
  },

  onScanBle() {
    if (this.data.scanning) {
      ble.stopScan();
      this.setData({ scanning: false });
      return;
    }
    this.setData({ devices: [], scanning: true, bleLog: '正在初始化蓝牙并扫描附近设备...' });
    ble.initAdapter()
      .then(() => ble.scanDevices((dev) => {
        const list = this.data.devices.slice();
        if (!list.some((d) => d.deviceId === dev.deviceId)) {
          list.push({
            deviceId: dev.deviceId,
            name: dev.name || dev.localName || '未命名设备',
            RSSI: dev.RSSI || 0,
          });
          this.setData({ devices: list });
        }
      }))
      .catch((err) => {
        this.setData({
          scanning: false,
          bleLog: `蓝牙初始化失败（请确认手机蓝牙与定位已开启）: ${err.errMsg || err.message || err}`,
        });
      });
  },

  onConnectDevice(evt) {
    const { id, name } = evt.currentTarget.dataset;
    ble.stopScan();
    this.setData({ scanning: false, bleLog: `正在连接 ${name}...` });
    ble.connectAndSubscribe(id, (msg) => {
      this.setData({ bleLog: `收到硬件回传: ${msg}` });
    })
      .then((session) => {
        this.bleSession = session;
        sensors.tapFeedback();
        this.setData({ bleConnected: true, bleLog: `已连接 ${name}` });
      })
      .catch((err) => {
        this.setData({ bleConnected: false, bleLog: `连接失败: ${err.errMsg || err.message || err}` });
      });
  },

  onSendPing() {
    if (!this.bleSession) return;
    ble.writeJsonLine(this.bleSession, { cmd: 'ping' })
      .then(() => this.setData({ bleLog: '已发送 ping 指令' }))
      .catch((err) => this.setData({ bleLog: `发送失败: ${err.errMsg || err.message || err}` }));
  },

  onToggleLed() {
    if (!this.bleSession) return;
    const next = !this.data.ledOn;
    ble.writeJsonLine(this.bleSession, { cmd: 'led', on: next ? 1 : 0 })
      .then(() => {
        sensors.tapFeedback();
        this.setData({ ledOn: next, bleLog: `已发送灯控指令 on=${next ? 1 : 0}` });
      })
      .catch((err) => this.setData({ bleLog: `发送失败: ${err.errMsg || err.message || err}` }));
  },
});
