// Check that the MAX30102 breakout answers at its I2C address 0x57 (wiki).
// The wiring powers the module only. Connect SDA and SCL to a 3.3 V I2C host before running this.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  Wire.beginTransmission(0x57);
  byte err = Wire.endTransmission();
  if (err == 0) {
    Serial.println("MAX30102 answers at 0x57");
  } else {
    Serial.print("no answer, error ");
    Serial.println(err);
  }
  delay(2000);
}
