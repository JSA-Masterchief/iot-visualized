// Blink the XIAO ESP32-C6's user LED (GPIO15, from the wiki's pin map) once a second.
// On ESP32 cores the number in pinMode and digitalWrite is the GPIO number.

const int USER_LED = 15;

void setup() {
  pinMode(USER_LED, OUTPUT);
}

void loop() {
  digitalWrite(USER_LED, HIGH);
  delay(500);
  digitalWrite(USER_LED, LOW);
  delay(500);
}
