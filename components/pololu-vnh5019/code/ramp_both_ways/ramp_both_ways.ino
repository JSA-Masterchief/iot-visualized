// VNH5019 motor test: ramp one direction, coast, ramp the other direction, coast. Repeats.
// Wiring: VDD -> 5V, GND -> GND, INA -> D7, INB -> D8, PWM -> D9.
// The motor and its power come from a separate 5.5 to 24 V supply on VIN and GND, never from the Uno.
// ENA/DIAGA and ENB/DIAGB have pull-ups on the board, so leave them open.
// The sketch drives INA high with INB low, then INB high with INA low. Check the datasheet truth table
// for which way that spins your motor. PWM sets the speed, and PWM low disables both outputs.

const int INA_PIN = 7;
const int INB_PIN = 8;
const int PWM_PIN = 9;

void drive(bool a, bool b, int speed) {
  digitalWrite(INA_PIN, a ? HIGH : LOW);
  digitalWrite(INB_PIN, b ? HIGH : LOW);
  analogWrite(PWM_PIN, speed);
}

void setup() {
  pinMode(INA_PIN, OUTPUT);
  pinMode(INB_PIN, OUTPUT);
  pinMode(PWM_PIN, OUTPUT);
  drive(false, false, 0);
}

void ramp(bool a, bool b) {
  for (int s = 0; s <= 255; s += 5) {
    drive(a, b, s);
    delay(40);
  }
  drive(false, false, 0);
  delay(1000);
}

void loop() {
  ramp(true, false);
  ramp(false, true);
}
