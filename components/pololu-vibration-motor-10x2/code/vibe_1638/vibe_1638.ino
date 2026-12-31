// Three short buzzes every two seconds.
// Wiring: D9 -> 1 kOhm -> NPN transistor base, emitter -> GND, motor lead A -> 3.3 V, lead B -> collector,
// 1N4001 diode across the motor (stripe toward the 3.3 V side).

const int MOTOR = 9;

void setup() {
  pinMode(MOTOR, OUTPUT);
}

void loop() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(MOTOR, HIGH); delay(150);
    digitalWrite(MOTOR, LOW);  delay(150);
  }
  delay(2000);
}
