// This part is wired to a real-time-clock chip (for example a DS3231 or PCF8523 crystal input), not to the Uno.
// This sketch just prints elapsed seconds from millis() so you can compare the clock later.

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("seconds: ");
  Serial.println(millis() / 1000);
  delay(1000);
}
