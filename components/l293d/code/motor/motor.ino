// One DC motor on an L293D (channels 1 and 2).
// Wiring: 1,2EN -> D9 (PWM), 1A -> D7, 2A -> D8, VCC1 -> 5V, VCC2 -> motor supply,
//         all GND -> GND, motor between 1Y and 2Y

const int EN = 9, A1_ = 7, A2_ = 8;

void drive(int speed) {             // -255 .. 255
  digitalWrite(A1_, speed > 0);
  digitalWrite(A2_, speed < 0);
  analogWrite(EN, abs(speed));
}

void setup() {
  pinMode(EN, OUTPUT); pinMode(A1_, OUTPUT); pinMode(A2_, OUTPUT);
}

void loop() {
  for (int s = 0; s <= 255; s += 5) { drive(s); delay(30); }
  delay(800);
  drive(0); delay(400);
  for (int s = 0; s >= -255; s -= 5) { drive(s); delay(30); }
  delay(800);
  drive(0); delay(400);
}
