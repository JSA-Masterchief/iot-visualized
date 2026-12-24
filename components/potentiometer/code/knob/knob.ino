// Turn the knob, change the LED brightness.
// Wiring: pot ends -> GND and 5V, wiper -> A0; D9 -> 220 Ohm -> LED -> GND

void setup() {
  pinMode(9, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);            // 0..1023
  analogWrite(9, raw / 4);             // 0..255
  Serial.println(raw);
  delay(20);
}
