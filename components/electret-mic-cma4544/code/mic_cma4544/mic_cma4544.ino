// Measure the swing on A0 over 50 ms: a rough sound level.
// Circuit (from the CMA-4544PF-W datasheet): OUT -> 2.2 kOhm -> 5 V; OUT -> 1 uF -> A0; GND -> GND.
// We added a 10 kOhm from A0 to GND (not in the datasheet) so the ADC input has a DC level.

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
  Serial.print("swing: ");
  Serial.println(hi - lo);
  delay(200);
}
