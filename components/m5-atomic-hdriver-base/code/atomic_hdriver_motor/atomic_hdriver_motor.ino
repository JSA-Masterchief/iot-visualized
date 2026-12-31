// Atomic HDriver Base: drives a DC motor through IN1 and IN2 (3.3 V logic from the host).
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set IN1_PIN and IN2_PIN to the Atom host's pins for IN1 and IN2 (docs host table).
#define IN1_PIN 21
#define IN2_PIN 22

void setup() {
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
}

void loop() {
  digitalWrite(IN2_PIN, LOW);
  digitalWrite(IN1_PIN, HIGH);   // forward
  delay(1000);
  digitalWrite(IN1_PIN, LOW);    // coast
  delay(500);
  digitalWrite(IN2_PIN, HIGH);   // reverse
  delay(1000);
  digitalWrite(IN2_PIN, LOW);
  delay(500);
}
