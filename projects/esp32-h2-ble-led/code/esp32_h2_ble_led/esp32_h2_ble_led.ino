// Bluetooth LED switch on an ESP32-H2: a writable BLE characteristic turns the LED on GPIO1 on and off.
// Write "1" to switch the LED on, "0" to switch it off.
// Wiring: LED anode to GPIO1 through 220 Ohm, cathode to GND.
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>

const char* SERVICE_UUID = "7a1c0001-5b2e-4f8d-9a10-2b6c1e0f0a01";
const char* LED_CHAR_UUID = "7a1c0002-5b2e-4f8d-9a10-2b6c1e0f0a01";
const int LED_PIN = 1;

class LedWrite : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* characteristic) override {
    String value = characteristic->getValue();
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
  BLEServer* server = BLEDevice::createServer();
  BLEService* service = server->createService(SERVICE_UUID);
  BLECharacteristic* ledChar = service->createCharacteristic(
      LED_CHAR_UUID, BLECharacteristic::PROPERTY_WRITE);
  ledChar->setCallbacks(new LedWrite());
  service->start();

  BLEAdvertising* advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("Advertising as ESP32-H2 LED");
}

void loop() {
  delay(1000);
}
