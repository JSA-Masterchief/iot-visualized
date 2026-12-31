// Comfort lights: an SHT31 on A4 (SDA) and A5 (SCL) reads humidity. Dry, comfortable and damp LEDs
// on D2, D3 and D4 show the band. The Serial Monitor prints the readings every two seconds.
#include <Wire.h>

const byte SHT_ADDR = 0x44;
const byte DRY_LED = 2;
const byte OK_LED = 3;
const byte DAMP_LED = 4;
const float DRY_BELOW = 35.0;     // percent relative humidity
const float DAMP_ABOVE = 60.0;

bool readSht(float &tempC, float &humPct) {
  Wire.beginTransmission(SHT_ADDR);
  Wire.write(0x2C);                // single shot, high repeatability, clock stretching
  Wire.write(0x06);
  if (Wire.endTransmission() != 0) return false;
  delay(20);
  if (Wire.requestFrom(SHT_ADDR, (byte)6) != 6) return false;
  uint8_t d[6];
  for (byte i = 0; i < 6; i++) d[i] = Wire.read();
  uint16_t rawT = ((uint16_t)d[0] << 8) | d[1];
  uint16_t rawH = ((uint16_t)d[3] << 8) | d[4];
  tempC = -45.0 + 175.0 * rawT / 65535.0;
  humPct = 100.0 * rawH / 65535.0;
  return true;
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  pinMode(DRY_LED, OUTPUT);
  pinMode(OK_LED, OUTPUT);
  pinMode(DAMP_LED, OUTPUT);
}

void loop() {
  float t = 0, h = 0;
  if (!readSht(t, h)) {
    Serial.println("SHT31 not answering");
    delay(2000);
    return;
  }

  digitalWrite(DRY_LED, h < DRY_BELOW ? HIGH : LOW);
  digitalWrite(OK_LED, (h >= DRY_BELOW && h <= DAMP_ABOVE) ? HIGH : LOW);
  digitalWrite(DAMP_LED, h > DAMP_ABOVE ? HIGH : LOW);

  Serial.print("temp ");
  Serial.print(t, 1);
  Serial.print(" C  humidity ");
  Serial.print(h, 1);
  Serial.println(" %");
  delay(2000);
}
