// LM741 as a non-inverting amplifier with gain 11 (1 + 10k / 1k), read on A0.
// Wiring: V+ (pin 7) -> +15 V, V- (pin 4) -> -15 V (a split supply; the Uno cannot power this part alone),
//         IN+ (pin 3) -> the signal (0 to 0.4 V), IN- (pin 2) -> 1 kOhm to GND and 10 kOhm to OUT (pin 6),
//         OUT (pin 6) -> A0 through a divider so the Uno sees 0 to 5 V.
// The sketch reads the scaled output on A0 and prints it.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output (scaled) V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(300);
}
