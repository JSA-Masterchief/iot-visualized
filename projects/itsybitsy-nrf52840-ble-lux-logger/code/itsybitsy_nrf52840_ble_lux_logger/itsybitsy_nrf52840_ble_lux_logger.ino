// Wireless lux logger on the Adafruit ItsyBitsy nRF52840 Express.
// A BH1750 reads light over I2C. Once a second the reading is sent to a
// phone over the BLE UART service. The LED on D9 is on while connected.
#include <Wire.h>
#include <BH1750.h>
#include <bluefruit.h>

const int STATUS_PIN = 9;

BH1750 lightMeter;
BLEUart bleuart;
unsigned long lastSend = 0;

void startBle() {
  Bluefruit.begin();
  Bluefruit.setName("Lux Logger");
  bleuart.begin();

  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);
}

void setup() {
  Serial.begin(115200);
  pinMode(STATUS_PIN, OUTPUT);

  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  startBle();
}

void loop() {
  digitalWrite(STATUS_PIN, Bluefruit.connected() ? HIGH : LOW);

  if (millis() - lastSend >= 1000) {
    lastSend = millis();
    float lux = lightMeter.readLightLevel();

    Serial.print("lux ");
    Serial.println(lux, 1);
    if (bleuart.notifyEnabled()) {
      bleuart.print("lux ");
      bleuart.println(lux, 1);
    }
  }
}
