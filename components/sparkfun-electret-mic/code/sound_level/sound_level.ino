// Print how much the sound level swings on the AUD output, over 50 ms windows.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0
// The AUD signal is centred on about 1.65 V (half of 3.3 V), so silence reads mid-scale, not zero.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023;
  int hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);
}
