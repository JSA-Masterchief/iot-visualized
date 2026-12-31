// Bluetooth LE pot sender for the Arduino Nano 33 BLE Rev2.
// The pot on A0 is published as a 0..100 value that a phone can read.
// The LED on D2 is on while a phone is connected.
#include <ArduinoBLE.h>

const int POT_PIN = A0;
const int LINK_LED = 2;

BLEService potService("19B10000-E8F2-537E-4F6C-D104768A1214");
BLEUnsignedCharCharacteristic levelChar(
    "19B10001-E8F2-537E-4F6C-D104768A1214", BLERead | BLENotify);

int lastSent = -1;

int potPercent() {
  return (analogRead(POT_PIN) * 100L) / 1023;
}

void setup() {
  Serial.begin(115200);
  pinMode(LINK_LED, OUTPUT);

  if (!BLE.begin()) {
    Serial.println("starting BLE failed");
    while (true) {}
  }

  BLE.setLocalName("Nano Pot");
  BLE.setAdvertisedService(potService);
  potService.addCharacteristic(levelChar);
  BLE.addService(potService);
  levelChar.writeValue((byte)potPercent());
  BLE.advertise();
  Serial.println("advertising as Nano Pot");
}

void loop() {
  BLEDevice central = BLE.central();
  digitalWrite(LINK_LED, central ? HIGH : LOW);

  if (central) {
    Serial.print("connected to ");
    Serial.println(central.address());
    while (central.connected()) {
      int level = potPercent();
      if (level != lastSent) {
        levelChar.writeValue((byte)level);
        lastSent = level;
        Serial.println(level);
      }
      delay(50);
    }
    Serial.println("disconnected");
    BLE.advertise();
  }
}
