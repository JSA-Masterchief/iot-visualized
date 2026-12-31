// SparkFun VM2020 analog MEMS microphone: measure the sound level from the differential output, no library.
// Wiring: VCC -> 3V3, GND -> GND, OUT+ -> A0, OUT- -> A1.
// Both outputs sit at about 0.8 V DC and move in opposite directions with sound (datasheet), so the signal is (OUT+ minus OUT-).
// This sketch takes the peak-to-peak value of that difference over 50 ms.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023, hi = -1023;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int d = analogRead(A0) - analogRead(A1);
    if (d < lo) lo = d;
    if (d > hi) hi = d;
  }
  Serial.println(hi - lo);
}
