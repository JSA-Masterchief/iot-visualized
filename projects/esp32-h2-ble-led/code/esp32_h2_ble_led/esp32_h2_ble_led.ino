// Bluetooth LED switch on an ESP32-H2: a writable BLE characteristic turns the LED on GPIO1 on and off.
// Write "1" to switch the LED on, "0" to switch it off.
// Wiring: LED anode to GPIO1 through 220 Ohm, cathode to GND.
// Needs the ESP32 board package 4.0 or newer (its BLE library uses BLE.begin()).
#include <BLE.h>

static const BLEUUID SERVICE_UUID("7a1c0001-5b2e-4f8d-9a10-2b6c1e0f0a01");
static const BLEUUID LED_CHAR_UUID("7a1c0002-5b2e-4f8d-9a10-2b6c1e0f0a01");
const int LED_PIN = 1;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  if (!BLE.begin("ESP32-H2 LED")) {
    Serial.println("Bluetooth did not start.");
    while (true) delay(1000);
  }
  BLEServer server = BLE.createServer();
  server.advertiseOnDisconnect(true);
  BLEService service = server.createService(SERVICE_UUID);
  BLECharacteristic ledChar = service.createCharacteristic(LED_CHAR_UUID, BLEProperty::Write,
                                                           BLEPermission::WriteOpen);
  ledChar.onWrite([](BLECharacteristic &c, const BLEConnInfo &conn) {
    String value = c.getStringValue();
    if (value.length() == 0) return;
    bool on = value[0] == '1';
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    Serial.println(on ? "LED on" : "LED off");
  });
  server.start();

  BLE.getAdvertising().addServiceUUID(SERVICE_UUID);
  BLE.startAdvertising();
  Serial.println("Advertising as ESP32-H2 LED");
}

void loop() {
  delay(1000);
}
