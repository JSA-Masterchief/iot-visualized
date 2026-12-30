// Three short buzzes every two seconds.
// Wiring: D9 -> 1 kOhm -> NPN transistor base (PN2222), emitter -> GND, motor red -> 5 V, motor blue -> collector,
// 1N4001 diode across the motor (stripe toward the 5 V side).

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
