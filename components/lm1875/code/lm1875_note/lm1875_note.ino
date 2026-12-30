// LM1875 20 W audio amplifier: this model is not wired to the Uno (it needs a split supply and a heatsink).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM1875: needs a split supply (16 V to 60 V total) and a heatsink. Read the datasheet first.");
}

void loop() {
  delay(1000);
}
