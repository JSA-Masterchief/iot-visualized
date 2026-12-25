// BLE temperature sensor: a BME280 temperature is published on the standard
// Environmental Sensing service (0x181A), characteristic Temperature (0x2A6E).
// The value is a signed 16-bit number in hundredths of a degree Celsius.
// Wiring: BME280 VIN to 3V3, GND to GND, SCK to GPIO22, SDI to GPIO21. SDO left open (address 0x77).
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

#define ESS_SERVICE_UUID "181A"
#define TEMP_CHAR_UUID   "2A6E"

Adafruit_BME280 bme;
BLECharacteristic* tempChar;
bool phoneConnected = false;

class ServerEvents : public BLEServerCallbacks {
  void onConnect(BLEServer* server) override {
    phoneConnected = true;
    Serial.println("Phone connected");
  }
  void onDisconnect(BLEServer* server) override {
    phoneConnected = false;
    Serial.println("Phone disconnected, advertising again");
    BLEDevice::startAdvertising();
  }
};

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!bme.begin(0x77)) {
    Serial.println("No BME280 found. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }

  BLEDevice::init("ESP32 Temp");
  BLEServer* server = BLEDevice::createServer();
  server->setCallbacks(new ServerEvents());

  BLEService* service = server->createService(ESS_SERVICE_UUID);
  tempChar = service->createCharacteristic(
      TEMP_CHAR_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  tempChar->addDescriptor(new BLE2902());   // lets a phone switch notifications on
  service->start();

  BLEAdvertising* advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(ESS_SERVICE_UUID);
  BLEDevice::startAdvertising();
  Serial.println("Advertising as ESP32 Temp");
}

void loop() {
  float celsius = bme.readTemperature();
  int16_t raw = (int16_t)lround(celsius * 100.0);
  tempChar->setValue((uint8_t*)&raw, sizeof(raw));
  if (phoneConnected) tempChar->notify();

  Serial.print("Temperature: ");
  Serial.print(celsius, 2);
  Serial.println(" C");
  delay(2000);
}
