// Fade the 3 mm red LED on a PWM pin. The 220 Ohm resistor is on the anode leg.

const int LED = 9;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v += 5) {
    analogWrite(LED, v);
    delay(20);
  }
  for (int v = 255; v >= 0; v -= 5) {
    analogWrite(LED, v);
    delay(20);
  }
}
