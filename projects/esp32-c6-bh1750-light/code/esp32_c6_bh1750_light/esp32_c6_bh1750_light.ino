// Lux meter on an ESP32-C6: a BH1750 on the I2C bus, SDA on GPIO23, SCL on GPIO22.
// Wiring: BH1750 VIN to 3V3, GND to GND. ADDR is left open (address 0x23).
#include <Wire.h>
#include <BH1750.h>

const int SDA_PIN = 23;
const int SCL_PIN = 22;

BH1750 lightMeter;

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  if (!lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE)) {
    Serial.println("No BH1750 found. Check SDA 23, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  Serial.println("BH1750 ready");
}

void loop() {
  float lux = lightMeter.readLightLevel();
  if (lux < 0) {
    Serial.println("Read error");
  } else {
    Serial.print(lux, 1);
    Serial.println(" lx");
  }
  delay(1000);
}
