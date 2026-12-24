// Beep a bare piezo disc with tone() at its rated 4.6 kHz.
// Wiring: lead 1 -> pin 8 (through 100 Ohm); lead 2 -> GND

const int PZ = 8;

void setup() {}

void loop() {
  tone(PZ, 4600, 200);
  delay(500);
  tone(PZ, 2300, 200);
  delay(500);
}
