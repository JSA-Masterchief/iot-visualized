// SparkFun Mono Audio Amp (TPA2005D1): play a tone through it, no library.
// Wiring: VCC -> 5V, GND -> GND, IN+ -> D9, IN- -> GND, speaker (8 ohm) across OUT+ and OUT- (not to ground).
// Leave SDN alone: it has a pull-up, so the amplifier is on. A raw 5 V square wave is loud; add a volume pot on the volume header or a resistor in series.

void setup() {
  tone(9, 440);                   // 440 Hz on pin 9
}

void loop() {
}
