// Pulse a 12 V solenoid through a logic-level MOSFET.
// Wiring: D9 -> 220 Ohm -> IRLZ44N gate (10 kOhm gate to GND); source -> GND;
//         drain -> solenoid -> +12 V; 1N4007 across the solenoid (band to +12 V)

void setup() {
  pinMode(9, OUTPUT);
}

void loop() {
  digitalWrite(9, HIGH); delay(150);      // short pulse: enough to pull in
  digitalWrite(9, LOW);  delay(1500);
}
