// Blink the onboard LED once a second. The Beetle ESP32-C3 wiki gives the LED pin as GPIO10 (LED/10).
const int LED_PIN = 10;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
