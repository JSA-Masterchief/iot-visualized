// Bluetooth servo remote on an ESP32-H2: servo signal on GPIO3, status LED on GPIO4 (through 220 Ohm).
// The phone writes one byte (0 to 180) to the angle characteristic; the servo moves toward it gradually.
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>

const int SERVO_PIN = 3;
const int LED_PIN = 4;
#define SERVICE_UUID "5a2e0b10-7c3d-4f1e-8b20-6d9a8c7e5f41"
#define ANGLE_UUID   "5a2e0b11-7c3d-4f1e-8b20-6d9a8c7e5f41"

volatile int targetAngle = 90;
int currentAngle = 90;
bool connected = false;

class ServerCb : public BLEServerCallbacks {
  void onConnect(BLEServer *s) override { connected = true; }
  void onDisconnect(BLEServer *s) override {
    connected = false;
    s->startAdvertising();
  }
};

class AngleCb : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic *c) override {
    String v = c->getValue();
    if (v.length() >= 1) {
      int a = (uint8_t)v[0];
      targetAngle = constrain(a, 0, 180);   // clamp: the servo has a stop at each end
    }
  }
};

void servoAngle(int deg) {
  int us = map(deg, 0, 180, 500, 2500);     // 50 Hz pulse, 500 to 2500 microseconds
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(SERVO_PIN, 50, 16);
  servoAngle(currentAngle);

  BLEDevice::init("ServoNode");
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new ServerCb());
  BLEService *service = server->createService(SERVICE_UUID);
  BLECharacteristic *angle = service->createCharacteristic(ANGLE_UUID,
      BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  angle->setCallbacks(new AngleCb());
  service->start();
  BLEAdvertising *adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  BLEDevice::startAdvertising();
}

void loop() {
  if (currentAngle != targetAngle) {        // move one degree at a time, about 20 ms per step
    currentAngle += (targetAngle > currentAngle) ? 1 : -1;
    servoAngle(currentAngle);
  }
  digitalWrite(LED_PIN, connected ? HIGH : LOW);
  Serial.print("angle "); Serial.println(currentAngle);
  delay(20);
}
