// PAM8403 class-D amplifier: this model is not wired to the Uno.
// It only prints a reminder.
void setup() {
  Serial.begin(9600);
  Serial.println("PAM8403: 2.5 V to 5.5 V supply, speakers across +/- outputs.");
}

void loop() {
  delay(1000);
}
