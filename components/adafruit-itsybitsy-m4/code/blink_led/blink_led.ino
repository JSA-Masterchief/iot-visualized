// Blink the on-board LED on pin 13 once a second. No wiring needed.
// LED_BUILTIN is pin 13 on this board (variant.h: PIN_LED_13).

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
