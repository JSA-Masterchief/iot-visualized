// Read the four channels of the KY-053 ADC (ADS1115-type, I2C address 0x48 with ADDR to GND).
// Library: "Adafruit ADS1X15" from the Library Manager.
#include <Wire.h>
#include <Adafruit_ADS1X15.h>

Adafruit_ADS1115 ads;

void setup() {
  Serial.begin(9600);
  if (!ads.begin(0x48)) {
    Serial.println("No ADC found at 0x48");
    while (true) {
    }
  }
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    int16_t raw = ads.readADC_SingleEnded(ch);
    Serial.print("A");
    Serial.print(ch);
    Serial.print(" = ");
    Serial.print(raw);
    Serial.print("  ");
  }
  Serial.println();
  delay(500);
}
