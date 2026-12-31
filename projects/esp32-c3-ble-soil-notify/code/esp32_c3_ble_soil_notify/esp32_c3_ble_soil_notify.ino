// Bluetooth soil sensor on an ESP32-C3: capacitive soil sensor on GPIO0, status LED on GPIO1.
// Publishes the moisture percent as a BLE characteristic that supports read and notify.
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

const int SOIL_PIN = 0;
const int LED_PIN = 1;
const int DRY_RAW = 2800;    // reading in air (calibrate)
const int WET_RAW = 1400;    // reading in water (calibrate)

#define SERVICE_UUID "6f1a0c10-2b3d-4c5e-8f60-7a8b9c0d1e21"
#define MOIST_UUID   "6f1a0c11-2b3d-4c5e-8f60-7a8b9c0d1e21"

BLECharacteristic *moistChar = nullptr;
bool phoneConnected = false;

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *server) override { phoneConnected = true; }
  void onDisconnect(BLEServer *server) override {
    phoneConnected = false;
    server->startAdvertising();          // keep advertising so the phone can reconnect
  }
};

int moisturePercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  int pct = map(sum / 8, DRY_RAW, WET_RAW, 0, 100);
  return constrain(pct, 0, 100);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);

  BLEDevice::init("SoilNode");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  BLEService *service = server->createService(SERVICE_UUID);
  moistChar = service->createCharacteristic(MOIST_UUID,
                                            BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  moistChar->addDescriptor(new BLE2902());
  service->start();

  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("advertising as SoilNode");
}

void loop() {
  int pct = moisturePercent();
  uint8_t value = (uint8_t)pct;
  moistChar->setValue(&value, 1);      // one byte: 0 to 100 percent
  if (phoneConnected) moistChar->notify();

  digitalWrite(LED_PIN, phoneConnected ? HIGH : LOW);   // LED on while a phone is connected
  Serial.print("moisture ");
  Serial.print(pct);
  Serial.println(phoneConnected ? " (connected)" : " (advertising)");
  delay(2000);
}
