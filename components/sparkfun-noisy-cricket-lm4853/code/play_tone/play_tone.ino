// SparkFun Noisy Cricket (LM4853): play a tone through it, no library.
// Wiring: VCC OUT -> 5V, GND (power) -> GND, LEFT IN -> D9, GND (input) -> GND, speaker (8 ohm) between LEFT OUT and GND.
// VCC OUT keeps the amplifier on whatever the knob says. A raw 5 V square wave is loud; turn the volume down first.

void setup() {
  tone(9, 440);                   // 440 Hz on pin 9
}

void loop() {
}
