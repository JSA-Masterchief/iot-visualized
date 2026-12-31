// Door open alert over Bluetooth on an ESP32-H2: reed switch on GPIO5 to GND, state LED on GPIO1 (through 220 Ohm).
// The door state is a text characteristic (CLOSED or OPEN) that notifies only when it changes.
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

const int REED_PIN = 5;
const int LED_PIN = 1;
#define SERVICE_UUID "7d4c1a20-3e5b-4b9d-a1f0-9c8e7d6b5a10"
#define DOOR_UUID    "7d4c1a21-3e5b-4b9d-a1f0-9c8e7d6b5a10"

BLECharacteristic *doorChar = nullptr;
bool connected = false;
bool lastOpen = false;

class Cb : public BLEServerCallbacks {
  void onConnect(BLEServer *s) override { connected = true; }
  void onDisconnect(BLEServer *s) override {
    connected = false;
    s->startAdvertising();
  }
};

void sendState(bool open) {
  const char *text = open ? "OPEN" : "CLOSED";
  doorChar->setValue(text);
  if (connected) doorChar->notify();
  Serial.println(text);
}

void setup() {
  Serial.begin(115200);
  pinMode(REED_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);

  BLEDevice::init("DoorNode");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new Cb());
  BLEService *service = server->createService(SERVICE_UUID);
  doorChar = service->createCharacteristic(DOOR_UUID,
                                           BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  doorChar->addDescriptor(new BLE2902());
  service->start();
  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();

  lastOpen = digitalRead(REED_PIN) == HIGH;   // magnet away = open (pin pulled up)
  sendState(lastOpen);
}

void loop() {
  bool open = digitalRead(REED_PIN) == HIGH;
  digitalWrite(LED_PIN, open ? HIGH : LOW);
  if (open != lastOpen) {                    // send only on a change
    delay(50);                               // debounce the reed
    if ((digitalRead(REED_PIN) == HIGH) == open) {
      lastOpen = open;
      sendState(open);
    }
  }
  delay(20);
}
