// Print the peak-to-peak swing of the AUD output over 50 ms windows.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0
// Quiet input sits at about half of VCC (about 1.65 V on 3.3 V), so read the swing, not the level.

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
  delay(100);
}
