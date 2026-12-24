// MAX9814: peak-to-peak sound level on A0 over 50 ms windows.
// Wiring: V+ -> 5V, GND -> GND, Out -> A0

void setup() {
  Serial.begin(115200);
}

void loop() {
  unsigned long t0 = millis();
  int lo = 1023, hi = 0;
  while (millis() - t0 < 50) {
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);      // bigger = louder
}
