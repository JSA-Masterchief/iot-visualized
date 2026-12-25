// BLE temperature sensor: a BME280 temperature is published on the standard
// Environmental Sensing service (0x181A), characteristic Temperature (0x2A6E).
// The value is a signed 16-bit number in hundredths of a degree Celsius.
// Wiring: BME280 VIN to 3V3, GND to GND, SCK to GPIO22, SDI to GPIO21. SDO left open (address 0x77).
// Needs the ESP32 board package 4.0 or newer (its BLE library uses BLE.begin()).
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <BLE.h>

static const BLEUUID ESS_SERVICE_UUID((uint16_t)0x181A);
static const BLEUUID TEMP_CHAR_UUID((uint16_t)0x2A6E);

Adafruit_BME280 bme;
BLECharacteristic tempChar;
bool phoneConnected = false;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!bme.begin(0x77)) {
    Serial.println("No BME280 found. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }

  if (!BLE.begin("ESP32 Temp")) {
    Serial.println("Bluetooth did not start.");
    while (true) delay(1000);
  }
  BLEServer server = BLE.createServer();
  server.onConnect([](BLEServer &s, const BLEConnInfo &conn) {
    phoneConnected = true;
    Serial.println("Phone connected");
  });
  server.onDisconnect([](BLEServer &s, const BLEConnInfo &conn, uint8_t reason) {
    phoneConnected = false;
    Serial.println("Phone disconnected, advertising again");
  });
  server.advertiseOnDisconnect(true);

  BLEService service = server.createService(ESS_SERVICE_UUID);
  // Notify makes the library add the descriptor a phone uses to switch notifications on
  tempChar = service.createCharacteristic(TEMP_CHAR_UUID, BLEProperty::Read | BLEProperty::Notify,
                                          BLEPermission::ReadOpen);
  server.start();

  BLE.getAdvertising().addServiceUUID(ESS_SERVICE_UUID);
  BLE.startAdvertising();
  Serial.println("Advertising as ESP32 Temp");
}

void loop() {
  float celsius = bme.readTemperature();
  int16_t raw = (int16_t)lround(celsius * 100.0);
  tempChar.setValue((uint8_t*)&raw, sizeof(raw));
  if (phoneConnected) tempChar.notify();

  Serial.print("Temperature: ");
  Serial.print(celsius, 2);
  Serial.println(" C");
  delay(2000);
}
