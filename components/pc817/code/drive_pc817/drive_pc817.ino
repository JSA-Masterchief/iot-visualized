// Drive the PC817's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a 330 Ohm resistor to the anode; cathode to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor.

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
