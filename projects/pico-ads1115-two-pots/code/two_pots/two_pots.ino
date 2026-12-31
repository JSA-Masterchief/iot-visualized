// Two-knob reader on a Pico. ADS1115 at 0x48 on I2C0 (SDA GP4, SCL GP5). Knob A on
// the ADS1115's A0, knob B on A1. LED on GP15 is dimmed by knob A (PWM).
#include <Wire.h>
#include <Adafruit_ADS1X15.h>

const int LED_PIN = 15;
Adafruit_ADS1115 ads;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  analogWriteRange(255);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!ads.begin(0x48)) {
    Serial.println("No ADS1115 at 0x48. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
  ads.setGain(GAIN_TWOTHIRDS);       // +/- 6.144 V range; the inputs stay under 3.3 V
}

void loop() {
  int16_t rawA = ads.readADC_SingleEnded(0);
  int16_t rawB = ads.readADC_SingleEnded(1);
  float voltsA = ads.computeVolts(rawA);
  float voltsB = ads.computeVolts(rawB);

  int brightness = constrain((int)(voltsA / 3.3 * 255), 0, 255);
  analogWrite(LED_PIN, brightness);

  Serial.print("A ");
  Serial.print(voltsA, 3);
  Serial.print(" V   B ");
  Serial.print(voltsB, 3);
  Serial.println(" V");
  delay(100);
}
