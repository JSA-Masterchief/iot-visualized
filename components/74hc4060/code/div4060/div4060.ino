// Measure the frequency on one 74HC4060 output (for example Q14 with a 32.768 kHz crystal -> 2 Hz).
// Wiring: Q14 -> D2, CLR -> GND, VCC -> 5V, GND -> GND, crystal network on CLKI/CLKO/CLKO(inverted)

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long h = pulseIn(2, HIGH, 3000000UL), l = pulseIn(2, LOW, 3000000UL);
  if (h && l) { Serial.print(1e6 / (h + l), 3); Serial.println(" Hz"); } else Serial.println("no signal");
}
