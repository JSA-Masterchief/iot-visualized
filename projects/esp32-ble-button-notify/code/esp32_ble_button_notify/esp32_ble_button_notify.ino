// Bluetooth LE button notifier on a LOLIN D32.
// Button on GPIO17 (to GND), LED on GPIO16.
// Advertises as "ESP32 Button" and notifies a count on each press.

#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

#define SERVICE_UUID "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define COUNT_UUID   "6e400003-b5a3-f393-e0a9-e50e24dcca9e"

const int BTN_PIN = 17;
const int LED_PIN = 16;

BLECharacteristic *countChar;
bool connected = false;
uint32_t presses = 0;
bool lastBtn = HIGH;

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer *server) { connected = true; Serial.println("Phone connected"); }
  void onDisconnect(BLEServer *server) {
    connected = false;
    Serial.println("Phone disconnected");
    BLEDevice::startAdvertising();   // allow the next connection
  }
};

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);

  BLEDevice::init("ESP32 Button");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());

  BLEService *service = server->createService(SERVICE_UUID);
  countChar = service->createCharacteristic(
      COUNT_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  countChar->addDescriptor(new BLE2902());
  countChar->setValue((uint8_t *)&presses, sizeof(presses));
  service->start();

  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("Advertising as ESP32 Button");
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    delay(30);
    presses++;
    countChar->setValue((uint8_t *)&presses, sizeof(presses));
    if (connected) countChar->notify();
    digitalWrite(LED_PIN, HIGH);
    Serial.printf("press %u\n", presses);
    delay(120);
    digitalWrite(LED_PIN, LOW);
  }
  lastBtn = b;
  delay(10);
}
