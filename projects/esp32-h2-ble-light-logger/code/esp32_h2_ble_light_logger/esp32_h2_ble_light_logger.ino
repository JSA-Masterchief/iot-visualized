// Bluetooth light meter on an ESP32-H2: TEMT6000 emitter on GPIO2 (ADC), status LED GPIO4 (through 220 Ohm).
// Publishes a brightness percentage as a BLE characteristic (read and notify).
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

const int LIGHT_PIN = 2;
const int LED_PIN = 4;
#define SERVICE_UUID "3c1f0a40-5b2e-4d8a-9a10-2f7c6e5d4b31"
#define LIGHT_UUID   "3c1f0a41-5b2e-4d8a-9a10-2f7c6e5d4b31"

BLECharacteristic *lightChar = nullptr;
bool connected = false;

class Callbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *s) override { connected = true; }
  void onDisconnect(BLEServer *s) override {
    connected = false;
    s->startAdvertising();
  }
};

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);

  BLEDevice::init("LightNode");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new Callbacks());
  BLEService *service = server->createService(SERVICE_UUID);
  lightChar = service->createCharacteristic(LIGHT_UUID,
                                            BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  lightChar->addDescriptor(new BLE2902());
  service->start();
  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("advertising as LightNode");
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(LIGHT_PIN);
  int pct = map(sum / 8, 0, 4095, 0, 100);       // brightness as a percentage of full scale
  pct = constrain(pct, 0, 100);

  uint8_t value = (uint8_t)pct;
  lightChar->setValue(&value, 1);
  if (connected) lightChar->notify();
  digitalWrite(LED_PIN, connected ? HIGH : LOW);

  Serial.print("light ");
  Serial.print(pct);
  Serial.println(connected ? " % (connected)" : " % (advertising)");
  delay(1000);
}
