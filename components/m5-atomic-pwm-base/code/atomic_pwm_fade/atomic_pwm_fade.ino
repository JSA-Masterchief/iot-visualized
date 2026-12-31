// Atomic PWM Base: sets the duty cycle of the PWM input from the host.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
// Set PWM_PIN to the Atom host's pin for PWM (docs host table).
#define PWM_PIN 21

void setup() {
  ledcAttach(PWM_PIN, 1000, 8);   // 1 kHz, 8-bit: an example rate, the docs do not give one
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {
    ledcWrite(PWM_PIN, duty);
    delay(20);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {
    ledcWrite(PWM_PIN, duty);
    delay(20);
  }
}
