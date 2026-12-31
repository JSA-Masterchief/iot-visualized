// Play a 440 Hz beep through the STEMMA Audio Amp: the input takes a line level signal, a tone() square wave is enough.
// Wiring: VIN -> 5V, GND -> GND, SIGNAL -> D9. Connect a 4 to 8 ohm speaker to VO+ and VO- (never to another amplifier).

const int PIN_SIGNAL = 9;

void setup() {
}

void loop() {
  tone(PIN_SIGNAL, 440);
  delay(500);
  noTone(PIN_SIGNAL);
  delay(1000);
}
