// Send a burst of about 38 kHz from the Grove infrared emitter on D3, then pause. No library.
// The Uno toggles D3 by hand, so the carrier is close to 38 kHz, not exact.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D3 (NC not used). The IR light is invisible: test it with a phone camera.

const int IR_PIN = 3;

void setup() {
  pinMode(IR_PIN, OUTPUT);
  digitalWrite(IR_PIN, LOW);
}

void burst(unsigned long microseconds) {
  unsigned long start = micros();
  while (micros() - start < microseconds) {
    digitalWrite(IR_PIN, HIGH);
    delayMicroseconds(13);
    digitalWrite(IR_PIN, LOW);
    delayMicroseconds(13);
  }
}

void loop() {
  burst(500000);   // 0.5 s of carrier
  delay(1500);
}
