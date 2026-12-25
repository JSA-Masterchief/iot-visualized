// Blink the board's built-in LED once a second. Needs no wiring: power the Pro Mini and upload.
// Board: Arduino Pro or Pro Mini, ATmega328P (3.3V, 8MHz). Select that in Tools > Processor.
// The guide says delay(1000) only lasts one second when the 8 MHz processor is selected.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(1000);
  digitalWrite(LED_BUILTIN, LOW);
  delay(1000);
}
