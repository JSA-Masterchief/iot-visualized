// Blink the red LED on D13
// No wiring needed. LED_BUILTIN is the board's onboard LED (active high in the Adafruit nRF52 core).

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
