// ChatMini <-> ChatDuino ESP32 BLE NUS Reference Firmware
// Non-blocking heartbeat using millis(); no delay() in loop().
// Service UUID: 6E400001-B5A3-F393-E0A9-E50E24DCCA9E
// RX UUID (Phone -> ESP32): 6E400002-B5A3-F393-E0A9-E50E24DCCA9E
// TX UUID (ESP32 -> Phone): 6E400003-B5A3-F393-E0A9-E50E24DCCA9E

#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

#define SERVICE_UUID "6E400001-B5A3-F393-E0A9-E50E24DCCA9E"
#define CHAR_RX_UUID "6E400002-B5A3-F393-E0A9-E50E24DCCA9E"
#define CHAR_TX_UUID "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"

#ifndef LED_BUILTIN
#define LED_BUILTIN 2
#endif

BLECharacteristic *pTxCharacteristic = nullptr;
volatile bool deviceConnected = false;
String rxBuffer = "";
unsigned long lastHeartbeatMs = 0;

class ChatMiniServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *pServer) override {
    deviceConnected = true;
  }
  void onDisconnect(BLEServer *pServer) override {
    deviceConnected = false;
    BLEDevice::startAdvertising();
  }
};

void handleJsonLine(const String &line) {
  Serial.print("[RX] ");
  Serial.println(line);
  if (line.indexOf("\"cmd\":\"led\"") >= 0) {
    bool turnOn = line.indexOf("\"on\":1") >= 0 || line.indexOf("\"on\":true") >= 0;
    digitalWrite(LED_BUILTIN, turnOn ? HIGH : LOW);
    if (deviceConnected && pTxCharacteristic) {
      String ack = String("{\"event\":\"led\",\"on\":") + (turnOn ? "1" : "0") + "}\n";
      pTxCharacteristic->setValue(ack.c_str());
      pTxCharacteristic->notify();
    }
  } else if (line.indexOf("\"cmd\":\"ping\"") >= 0) {
    if (deviceConnected && pTxCharacteristic) {
      String pong = String("{\"event\":\"pong\",\"uptime_ms\":") + String(millis()) + "}\n";
      pTxCharacteristic->setValue(pong.c_str());
      pTxCharacteristic->notify();
    }
  }
}

class ChatMiniRxCallbacks : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *pCharacteristic) override {
    String chunk = pCharacteristic->getValue().c_str();
    rxBuffer += chunk;
    int newlineIdx = rxBuffer.indexOf('\n');
    while (newlineIdx >= 0) {
      String line = rxBuffer.substring(0, newlineIdx);
      line.trim();
      if (line.length() > 0) {
        handleJsonLine(line);
      }
      rxBuffer = rxBuffer.substring(newlineIdx + 1);
      newlineIdx = rxBuffer.indexOf('\n');
    }
  }
};

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  BLEDevice::init("ChatMini-ESP32");
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new ChatMiniServerCallbacks());

  BLEService *pService = pServer->createService(SERVICE_UUID);
  pTxCharacteristic = pService->createCharacteristic(
    CHAR_TX_UUID,
    BLECharacteristic::PROPERTY_NOTIFY
  );
  pTxCharacteristic->addDescriptor(new BLE2902());

  BLECharacteristic *pRxCharacteristic = pService->createCharacteristic(
    CHAR_RX_UUID,
    BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR
  );
  pRxCharacteristic->setCallbacks(new ChatMiniRxCallbacks());

  pService->start();
  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->addServiceUUID(SERVICE_UUID);
  pAdvertising->setScanResponse(true);
  BLEDevice::startAdvertising();
  Serial.println("ChatMini BLE ready: ChatMini-ESP32");
}

void loop() {
  unsigned long now = millis();
  if (deviceConnected && (now - lastHeartbeatMs >= 3000)) {
    lastHeartbeatMs = now;
    String hb = String("{\"event\":\"heartbeat\",\"uptime_ms\":") + String(now) + "}\n";
    pTxCharacteristic->setValue(hb.c_str());
    pTxCharacteristic->notify();
  }
}
