// Arduino Nano: A6 and A7 can only be read with analogRead.
// Wiring: a potentiometer's ends to 5V and GND, its middle pin to A6.

void setup() {
  Serial.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  int raw = analogRead(A6);              // works: 0..1023
  // digitalRead(A6) would always fail - A6 has no digital input buffer.

  // light the L LED when the pot is past half way
  digitalWrite(LED_BUILTIN, raw > 511 ? HIGH : LOW);

  Serial.print("A6 = ");
  Serial.println(raw);
  delay(200);
}
