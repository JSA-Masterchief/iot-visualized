// TL081 single op amp: this model is not wired to the Uno (it needs a split or wide supply).
// This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TL081: needs a split supply (+/-2.25 V to +/-20 V). Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
