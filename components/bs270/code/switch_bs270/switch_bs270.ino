// Switch a load with a logic-level N-channel MOSFET on pin D7: on for one second, off for one second.
// Wiring: gate through a 100 Ohm resistor to D7; source to GND. The load sits between its supply and the drain.

const int GATE_PIN = 7;

void setup() {
  pinMode(GATE_PIN, OUTPUT);
}

void loop() {
  digitalWrite(GATE_PIN, HIGH);
  delay(1000);
  digitalWrite(GATE_PIN, LOW);
  delay(1000);
}
