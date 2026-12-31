// Bluetooth LED switch on an ESP32-H2: a writable BLE characteristic turns the LED on GPIO1 on and off.
// Write "1" to switch the LED on, "0" to switch it off.
// Wiring: LED anode to GPIO1 through 220 Ohm, cathode to GND.
// Uses the BLE library that ships with the ESP32 board package (BLEDevice API).
#include <BLEDevice.h>
#include <BLEServer.h>

#define SERVICE_UUID  "7a1c0001-5b2e-4f8d-9a10-2b6c1e0f0a01"
#define LED_CHAR_UUID "7a1c0002-5b2e-4f8d-9a10-2b6c1e0f0a01"
const int LED_PIN = 1;

class Restart : public BLEServerCallbacks {
  void onDisconnect(BLEServer *s) override { BLEDevice::startAdvertising(); }
};

class LedWrite : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *c) override {
    String value = c->getValue();
    if (value.length() == 0) return;
    bool on = value[0] == '1';
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    Serial.println(on ? "LED on" : "LED off");
  }
};

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  BLEDevice::init("ESP32-H2 LED");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new Restart());
  BLEService *service = server->createService(SERVICE_UUID);
  BLECharacteristic *ledChar = service->createCharacteristic(LED_CHAR_UUID, BLECharacteristic::PROPERTY_WRITE);
  ledChar->setCallbacks(new LedWrite());
  service->start();

  BLEDevice::getAdvertising()->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("Advertising as ESP32-H2 LED");
}

void loop() {
  delay(1000);
}
