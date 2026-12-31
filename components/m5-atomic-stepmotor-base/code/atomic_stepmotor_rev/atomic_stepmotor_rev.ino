// Atomic Stepmotor Base: one revolution of a 200-step motor using STEP and DIR.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set STEP_PIN and DIR_PIN to the Atom host's pins for STEP and DIR (docs host table).
// 200 steps per turn is a typical 1.8 degree motor. The DIP switch sets the real count per turn.
#define STEP_PIN 21
#define DIR_PIN  22

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(DIR_PIN, HIGH);
}

void loop() {
  for (int i = 0; i < 200; i++) {
    digitalWrite(STEP_PIN, HIGH);
    delayMicroseconds(800);
    digitalWrite(STEP_PIN, LOW);
    delayMicroseconds(800);
  }
  delay(1000);
}
