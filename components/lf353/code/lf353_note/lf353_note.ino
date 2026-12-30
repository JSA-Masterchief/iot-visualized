// LF353 dual JFET op amp: this part needs a split supply (+/-3.5 V to +/-18 V).
// It is not wired to the Uno in this model. This sketch only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("LF353: needs a split supply. Read the datasheet before wiring it.");
}

void loop() {
  delay(1000);
}
