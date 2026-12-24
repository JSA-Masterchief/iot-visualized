// Pico W: blink the onboard LED (driven by the CYW43439 Wi-Fi chip).

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH); delay(300);
  digitalWrite(LED_BUILTIN, LOW);  delay(300);
}
