// Grove sound sensor on A0. It reports how loud the room is, not the sound itself.
// Read the peak-to-peak swing of the analog output over 50 ms: a bigger number means more sound.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC left unconnected).

const int SOUND_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023;
  int hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.print("sound level (peak to peak): ");
  Serial.println(hi - lo);
  delay(100);
}
