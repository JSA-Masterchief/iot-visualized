// Track the peak of the DFR0052 piezo output on A0 over half a second, then print it.
// The output needs no supply, but the Uno's analog reference is still 5 V, so the peak is printed in volts.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int peak = 0;
  unsigned long start = millis();
  while (millis() - start < 500) {
    int v = analogRead(A0);
    if (v > peak) {
      peak = v;
    }
  }
  Serial.print("peak volts ");
  Serial.println(peak * 5.0 / 1023.0, 3);
}
