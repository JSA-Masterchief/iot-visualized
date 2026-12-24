// Measure the swing of the MAX4466 microphone amplifier on A0: the peak-to-peak raw reading over 50 ms.
// Wiring: VCC -> 3V3, GND -> GND, OUT -> A0. The output sits at half of VCC when the room is quiet.
// The gain trimmer on the board sets how much the signal is amplified.

void setup() {
  Serial.begin(115200);
}

void loop() {
  unsigned long start = millis();
  int lo = 1023;
  int hi = 0;
  while (millis() - start < 50) {
    int s = analogRead(A0);
    if (s < lo) lo = s;
    if (s > hi) hi = s;
  }
  Serial.print("swing (raw counts): ");
  Serial.println(hi - lo);
}
