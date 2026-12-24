// PWM a DC motor from pin 9 with a 10 V gate supply, ramping up and down.
// Wiring: see this part's wiring list. This part needs about 10 V on the gate: a 5 V pin is not enough for full on.

const int CTRL = 9;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  for (int d = 0; d <= 255; d += 3) { analogWrite(CTRL, d); delay(15); }
  for (int d = 255; d >= 0; d -= 3) { analogWrite(CTRL, d); delay(15); }
}
