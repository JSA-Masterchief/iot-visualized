// UNO R4 Minima: a real analog sine wave from the 12-bit DAC on A0.
// Wiring: A0 -> scope or a speaker through a capacitor; GND -> GND

void setup() {
  analogWriteResolution(12);
}

void loop() {
  for (int i = 0; i < 360; i += 4) {
    analogWrite(A0, 2048 + 2000 * sin(i * PI / 180.0));
    delayMicroseconds(200);
  }
}
