// Read the output of a TL072 audio preamp, biased to mid-supply, on A0 and print its peak level.
// Wiring: 1OUT -> 1 kOhm -> A0 (preamp biased around 2.5 V), supplies as in your preamp circuit

void setup() {
  Serial.begin(115200);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 50) { int v = analogRead(A0); lo = min(lo, v); hi = max(hi, v); }
  Serial.println(hi - lo);
}
