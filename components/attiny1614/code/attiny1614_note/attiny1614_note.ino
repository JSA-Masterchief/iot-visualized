// ATtiny1614: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("ATtiny1614: program it over UPDI with megaTinyCore; the Uno core cannot build for it.");
}

void loop() {
  delay(1000);
}
