// PCF8591 on the Uno I2C bus. Control byte bit 6 enables the analog output, bits 1..0 pick the input channel.
// The default address with A0..A2 tied to GND is 0x48.
#include <Wire.h>

const uint8_t PCF_ADDR = 0x48;

uint8_t readChannel(uint8_t ch) {
  Wire.beginTransmission(PCF_ADDR);
  Wire.write(ch & 0x03);          // control byte: analog input channel
  Wire.endTransmission();
  Wire.requestFrom(PCF_ADDR, (uint8_t)2);
  Wire.read();                    // first byte is the previous conversion; discard it
  return Wire.read();             // second byte is the new conversion, 0..255
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  uint8_t v = readChannel(0);
  Serial.print("AIN0 = ");
  Serial.println(v);
  delay(500);
}
