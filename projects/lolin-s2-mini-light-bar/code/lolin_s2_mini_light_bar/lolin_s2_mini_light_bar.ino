// Light level bar on a LOLIN S2 Mini: BH1750 on I2C (SDA GPIO8, SCL GPIO9), LEDs on GPIO4, GPIO5 and GPIO6 (through 220 Ohm).
#include <Wire.h>
#include <BH1750.h>

const int SDA_PIN = 8;
const int SCL_PIN = 9;
const int LEDS[3] = {4, 5, 6};
const float STEP_LUX[3] = {50.0, 300.0, 1000.0};   // lux needed to light LED 1, 2 and 3

BH1750 light;

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
}

void loop() {
  float lux = light.readLightLevel();
  for (int i = 0; i < 3; i++) {
    digitalWrite(LEDS[i], lux >= STEP_LUX[i] ? HIGH : LOW);
  }
  Serial.print("lux ");
  Serial.println(lux, 0);
  delay(500);
}
