// TDA2030 audio power amplifier: this model is not wired to the Uno (it needs a split supply).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TDA2030: needs a split supply (+/-6 V to +/-18 V). Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
