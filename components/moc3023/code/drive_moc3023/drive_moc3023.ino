// Drive the MOC3023's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// Pins 4 and 6 are the mains-side main terminals: they are not wired to the Uno.
// Mains voltage must never reach the Uno.

const int LED_PIN = 7;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
