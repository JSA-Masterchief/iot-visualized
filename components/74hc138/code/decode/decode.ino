// Select each of the 74HC138's eight outputs in turn.
// Wiring: A -> D2, B -> D3, C -> D4, G1 -> 5V, G2A and G2B -> GND, VCC -> 5V, GND -> GND
//         each Y output -> 1 kOhm -> LED -> 5V (the selected one lights, since outputs are active low)

void setup() {
  for (int p = 2; p <= 4; p++) pinMode(p, OUTPUT);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    for (int b = 0; b < 3; b++) digitalWrite(2 + b, bitRead(n, b));
    delay(250);
  }
}
