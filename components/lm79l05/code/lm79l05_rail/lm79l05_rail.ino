// Negative rail check: the LM79L05 output is below ground, so the Uno cannot read it directly.
// Use a level shifter or an op amp before A0. This sketch only prints a reminder; no wiring is needed.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println("The LM79L05 output is below ground: measure it with a meter, not A0.");
  delay(2000);
}
