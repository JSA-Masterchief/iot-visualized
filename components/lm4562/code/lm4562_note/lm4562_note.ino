// LM4562 dual audio op amp: this part needs a split supply (+/-2.5 V to +/-17 V).
// It is not wired to the Uno in this model. This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4562: needs a split supply. Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
