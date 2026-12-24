// Play a 440 Hz square-wave tone through the PAM8302 on pin D9.
// Wiring: Vin -> 5V, Gnd -> GND, A+ -> D9, A- -> GND (tied to ground for a single-ended input).
// The speaker goes to the amplifier's + and - terminals, not to ground.

void setup() {
  tone(9, 440);
}

void loop() {
  // the tone keeps playing in the background
}
