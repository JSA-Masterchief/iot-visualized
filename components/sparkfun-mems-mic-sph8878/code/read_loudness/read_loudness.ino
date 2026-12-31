// SparkFun Analog MEMS Microphone (SPH8878LR5H-1): measure how loud it is, no library.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0.
// The on-board op-amp biases the signal at half of VCC (product page), so the loudness is how far the reading swings around the middle.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {           // look at 50 ms of signal
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);                  // peak to peak
}
