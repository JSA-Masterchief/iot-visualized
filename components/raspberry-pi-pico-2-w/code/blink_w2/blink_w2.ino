// Pico 2 W: blink the onboard LED. The LED is driven by the CYW43439 wireless chip,
// so the Arduino core's LED_BUILTIN handles it.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(300);
  digitalWrite(LED_BUILTIN, LOW);
  delay(300);
}
