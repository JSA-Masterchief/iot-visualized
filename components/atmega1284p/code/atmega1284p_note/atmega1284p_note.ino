// ATmega1284P: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("ATmega1284P: install MightyCore in the Arduino IDE to build for it; the Uno core targets a different chip.");
}

void loop() {
  delay(1000);
}
