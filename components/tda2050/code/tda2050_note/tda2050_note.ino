// TDA2050 audio power amplifier: this model is not wired to the Uno (it needs a split supply and a heatsink).
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("TDA2050: needs +/-4.5 V to +/-25 V and a heatsink. Read the datasheet first.");
}

void loop() {
  delay(1000);
}
