// The output of a 79xx is NEGATIVE, so an Uno analog pin cannot read it (analog pins take 0 V to 5 V).
// Use a multimeter on the output. This sketch only blinks the built-in LED to show the board is running.
// Wiring: negative supply -> IN (pin 2), GND (pin 1) -> GND, OUT (pin 3) -> load.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
