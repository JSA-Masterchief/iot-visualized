// Drive the 4N26's LED input from pin D7: on for one second, off for one second.
// Wiring: D7 through a series resistor to the anode (pin 1); cathode (pin 2) to GND.
// The output side is not wired here: it needs its own supply and a pull-up resistor on pin 5.
// Pick the series resistor from the LED current you want (the calculation is in the datasheet's IF rating).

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
