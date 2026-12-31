// Find the 1-wire device on D2 (the Grove thermocouple amplifier, MAX31850K) and print its 64-bit ROM code.
// The wiki: 1-wire thermocouple amplifier, K type only, 3.3 V / 5 V. This sketch does not decode the temperature;
// read the MAX31850K datasheet for the register format.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
#include <OneWire.h>

OneWire ow(2);

void setup() {
  Serial.begin(9600);
}

void loop() {
  byte addr[8];
  if (!ow.search(addr)) {
    Serial.println("no 1-wire device found");
    ow.reset_search();
    delay(2000);
    return;
  }
  Serial.print("ROM ");
  for (byte i = 0; i < 8; i++) {
    if (addr[i] < 16) Serial.print('0');
    Serial.print(addr[i], HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(2000);
}
