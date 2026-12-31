// Switch the converter output on the bq25185 board on and off with its EN pad, once a second.
// Wiring: GND -> GND, EN -> D2. The board is powered from a battery or USB, not from the Arduino.
// Bringing EN low disables the converter output (guide).

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);   // output on
  delay(1000);
  digitalWrite(PIN_EN, LOW);    // output off
  delay(1000);
}
