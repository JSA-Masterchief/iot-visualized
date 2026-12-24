// White LED on a PWM pin, with 100 Ohm in series on the anode leg (about 17 mA at 5 V).
const int LED = 9;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v += 5) {
    analogWrite(LED, v);
    delay(20);
  }
}
