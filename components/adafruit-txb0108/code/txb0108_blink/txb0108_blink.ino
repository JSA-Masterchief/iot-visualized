// Send a slow square wave from the 5V Arduino through the TXB0108 so a 3.3V device sees it on A1.
// Wiring: VCCA -> 3V3, VCCB -> 5V, GND -> GND, B1 -> D2. Connect A1 to your 3.3V input; OE has a 10K pullup so it is enabled.
// The TXB0108 senses the direction by itself: it only suits push-pull signals, not I2C.

const int PIN_B1 = 2;

void setup() {
  pinMode(PIN_B1, OUTPUT);
}

void loop() {
  digitalWrite(PIN_B1, HIGH);
  delay(500);
  digitalWrite(PIN_B1, LOW);
  delay(500);
}
