// Select each channel of the TCA9548A in turn and scan it for devices.
// Wiring: VIN -> 5V, GND -> GND, SDA -> A4, SCL -> A5
// The multiplexer answers at 0x70; writing one bit of a byte picks the channel.

#include <Wire.h>

const byte MUX = 0x70;

void selectChannel(byte bits) {
  Wire.beginTransmission(MUX);
  Wire.write(bits);
  Wire.endTransmission();
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
}

void loop() {
  for (byte ch = 0; ch < 8; ch++) {
    selectChannel(1 << ch);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(": ");
    int found = 0;
    for (byte a = 1; a < 127; a++) {
      if (a == MUX) continue;
      Wire.beginTransmission(a);
      if (Wire.endTransmission() == 0) {
        Serial.print("0x");
        Serial.print(a, HEX);
        Serial.print(' ');
        found++;
      }
    }
    if (!found) Serial.print("none");
    Serial.println();
  }
  selectChannel(0);   // turn all channels off
  Serial.println();
  delay(3000);
}
