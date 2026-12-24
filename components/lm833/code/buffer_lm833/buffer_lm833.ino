// LM833 amplifier 1 as a voltage follower. The Uno cannot power this part (it needs a negative rail):
// power it from a +9 V / -9 V split supply (two 9 V batteries, or a bench supply) with the common point tied to GND.
// Wiring: VCC+ (pin 8) -> +9 V, VCC- (pin 4) -> -9 V, 1IN+ (pin 3) -> the signal (keep it within the rails),
//         1IN- (pin 2) -> 1OUT (pin 1) (feedback), 1OUT (pin 1) -> A0 through 10 kOhm and a divider
//         (the Uno reads 0 to 5 V; the output swings more than that, so scale it down first).
// The sketch reads the scaled output on A0.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output (scaled) V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
