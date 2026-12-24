// Read the peak level of an NE5532 audio stage (biased to mid-supply) on A0.

void setup() {
  Serial.begin(115200);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 50) { int v = analogRead(A0); lo = min(lo, v); hi = max(hi, v); }
  Serial.println(hi - lo);
}
