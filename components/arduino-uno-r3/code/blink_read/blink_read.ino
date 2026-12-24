// Blink the onboard "L" LED (pin 13) and print the voltage on A0.
// Wiring: a potentiometer's ends to 5V and GND, its middle pin to A0.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));   // toggle

  int raw = analogRead(A0);                 // 0..1023 for 0..5 V
  float volts = raw * (5.0 / 1023.0);
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print("  (");
  Serial.print(volts, 2);
  Serial.println(" V)");

  delay(500);
}
