// ChatMini <-> ChatDuino BLE helper (Nordic UART Service, 20-byte packet safe)
const SERVICE_UUID = '6E400001-B5A3-F393-E0A9-E50E24DCCA9E';
const RX_UUID = '6E400002-B5A3-F393-E0A9-E50E24DCCA9E';
const TX_UUID = '6E400003-B5A3-F393-E0A9-E50E24DCCA9E';

function utf8ToBuffer(text) {
  const utf8 = unescape(encodeURIComponent(text));
  const bytes = new Uint8Array(utf8.length);
  for (let i = 0; i < utf8.length; i += 1) {
    bytes[i] = utf8.charCodeAt(i);
  }
  return bytes.buffer;
}

function bufferToUtf8(buffer) {
  const bytes = new Uint8Array(buffer);
  let raw = '';
  for (let i = 0; i < bytes.length; i += 1) {
    raw += String.fromCharCode(bytes[i]);
  }
  try {
    return decodeURIComponent(escape(raw));
  } catch (err) {
    return raw;
  }
}

function initAdapter() {
  return new Promise((resolve, reject) => {
    wx.openBluetoothAdapter({
      success: resolve,
      fail: reject,
    });
  });
}

function scanDevices(onDevice) {
  wx.onBluetoothDeviceFound((res) => {
    (res.devices || []).forEach((dev) => {
      if (dev.name || dev.localName) {
        onDevice(dev);
      }
    });
  });
  return new Promise((resolve, reject) => {
    wx.startBluetoothDevicesDiscovery({
      allowDuplicatesKey: false,
      success: resolve,
      fail: reject,
    });
  });
}

function stopScan() {
  return new Promise((resolve) => {
    wx.stopBluetoothDevicesDiscovery({ complete: resolve });
  });
}

function findMatchingUuid(items, targetUuid) {
  const upper = targetUuid.toUpperCase();
  const exact = items.find((item) => (item.uuid || '').toUpperCase() === upper);
  return exact || items[0] || null;
}

function connectAndSubscribe(deviceId, onMessage) {
  return new Promise((resolve, reject) => {
    wx.createBLEConnection({
      deviceId,
      timeout: 10000,
      success: () => {
        wx.getBLEDeviceServices({
          deviceId,
          success: (srvRes) => {
            const service = findMatchingUuid(srvRes.services || [], SERVICE_UUID);
            if (!service) {
              reject(new Error('未找到可用 BLE 服务'));
              return;
            }
            wx.getBLEDeviceCharacteristics({
              deviceId,
              serviceId: service.uuid,
              success: (charRes) => {
                const chars = charRes.characteristics || [];
                const writeChar =
                  chars.find((c) => (c.uuid || '').toUpperCase() === RX_UUID) ||
                  chars.find((c) => c.properties && (c.properties.write || c.properties.writeNoResponse));
                const notifyChar =
                  chars.find((c) => (c.uuid || '').toUpperCase() === TX_UUID) ||
                  chars.find((c) => c.properties && (c.properties.notify || c.properties.indicate));

                if (!writeChar) {
                  reject(new Error('未找到可写特征值'));
                  return;
                }

                if (notifyChar) {
                  wx.onBLECharacteristicValueChange((evt) => {
                    if (typeof onMessage === 'function') {
                      onMessage(bufferToUtf8(evt.value));
                    }
                  });
                  wx.notifyBLECharacteristicValueChange({
                    deviceId,
                    serviceId: service.uuid,
                    characteristicId: notifyChar.uuid,
                    state: true,
                    complete: () => resolve({ deviceId, serviceId: service.uuid, writeCharId: writeChar.uuid }),
                  });
                } else {
                  resolve({ deviceId, serviceId: service.uuid, writeCharId: writeChar.uuid });
                }
              },
              fail: reject,
            });
          },
          fail: reject,
        });
      },
      fail: reject,
    });
  });
}

async function writeJsonLine(session, payload) {
  const text = `${JSON.stringify(payload)}\n`;
  const full = new Uint8Array(utf8ToBuffer(text));
  const chunkSize = 20;
  for (let offset = 0; offset < full.length; offset += chunkSize) {
    const slice = full.slice(offset, offset + chunkSize);
    await new Promise((resolve, reject) => {
      wx.writeBLECharacteristicValue({
        deviceId: session.deviceId,
        serviceId: session.serviceId,
        characteristicId: session.writeCharId,
        value: slice.buffer,
        success: resolve,
        fail: reject,
      });
    });
  }
}

module.exports = {
  SERVICE_UUID,
  RX_UUID,
  TX_UUID,
  initAdapter,
  scanDevices,
  stopScan,
  connectAndSubscribe,
  writeJsonLine,
};
