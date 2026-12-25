// Blink the onboard LED once a second. The FireBeetle manual gives LED_BUILTIN as D9 (GPIO2).
#define LED_PIN D9

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(1000);
  digitalWrite(LED_PIN, LOW);
  delay(1000);
}
