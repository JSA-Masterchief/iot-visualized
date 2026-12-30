// TDA2003 audio amplifier: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TDA2003: 8 V to 18 V single supply, tab is ground, needs a heatsink.");
}

void loop() {
  delay(1000);
}
