// The LM337 output is negative, so the Uno's ADC (0 to 5 V) cannot read it directly.
// Level-shift it first: a resistor divider from a positive reference, read on A0, then convert back by formula.
// This sketch only prints that note.
void setup() {
  Serial.begin(9600);
  Serial.println("LM337 output is negative: level-shift it before the ADC.");
}

void loop() {
  delay(1000);
}
