// Read the SHT30 temperature and humidity every two seconds over I2C (no library).
// Address 0x44: the shield ties ADDR to GND when jumper SJ1 is closed (SHT30 datasheet, table 7).
// Command 0x2400: single shot, high repeatability, clock stretching disabled (SHT30 datasheet, table 8).
// The CRC bytes are read but not checked in this sketch.
#include <Wire.h>

const uint8_t SHT30_ADDR = 0x44;

void setup() {
  Serial.begin(115200);
  Wire.begin();                       // ESP8266 default: SDA = D2 (GPIO4), SCL = D1 (GPIO5)
}

void loop() {
  Wire.beginTransmission(SHT30_ADDR);
  Wire.write(0x24);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) {
    Serial.println("No SHT30 found. Check jumper SJ1 and the wiring.");
    delay(2000);
    return;
  }
  delay(20);                          // the datasheet gives 12.5 ms typical for high repeatability
  if (Wire.requestFrom(SHT30_ADDR, (uint8_t)6) != 6) {
    Serial.println("Short read from SHT30.");
    delay(2000);
    return;
  }
  uint8_t b[6];
  for (int i = 0; i < 6; i++) {
    b[i] = Wire.read();
  }
  uint16_t rawT = ((uint16_t)b[0] << 8) | b[1];
  uint16_t rawRH = ((uint16_t)b[3] << 8) | b[4];
  float tempC = -45.0 + 175.0 * rawT / 65535.0;     // datasheet conversion
  float rh = 100.0 * rawRH / 65535.0;
  Serial.print("Temperature: ");
  Serial.print(tempC, 1);
  Serial.print(" C   Humidity: ");
  Serial.print(rh, 1);
  Serial.println(" %RH");
  delay(2000);
}
