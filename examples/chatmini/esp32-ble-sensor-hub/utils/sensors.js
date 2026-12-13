// Phone sensor and hardware-permission wrappers for WeChat Mini Programs

function startAccelerometer(onData, onError) {
  wx.onAccelerometerChange(onData);
  wx.startAccelerometer({
    interval: 'ui',
    fail: (err) => onError && onError(err),
  });
}

function stopAccelerometer() {
  wx.stopAccelerometer({});
  wx.offAccelerometerChange();
}

function startCompass(onData, onError) {
  wx.onCompassChange(onData);
  wx.startCompass({
    fail: (err) => onError && onError(err),
  });
}

function stopCompass() {
  wx.stopCompass({});
  wx.offCompassChange();
}

function startDeviceMotion(onData, onError) {
  wx.onDeviceMotionChange(onData);
  wx.startDeviceMotionListening({
    interval: 'ui',
    fail: (err) => onError && onError(err),
  });
}

function stopDeviceMotion() {
  wx.stopDeviceMotionListening({});
  wx.offDeviceMotionChange();
}

function scanQrCode() {
  return new Promise((resolve, reject) => {
    wx.scanCode({
      onlyFromCamera: false,
      success: resolve,
      fail: reject,
    });
  });
}

function tapFeedback() {
  wx.vibrateShort({ type: 'light' });
}

function setKeepAwake(keepScreenOn) {
  return new Promise((resolve) => {
    wx.setKeepScreenOn({ keepScreenOn, complete: resolve });
  });
}

module.exports = {
  startAccelerometer,
  stopAccelerometer,
  startCompass,
  stopCompass,
  startDeviceMotion,
  stopDeviceMotion,
  scanQrCode,
  tapFeedback,
  setKeepAwake,
};
