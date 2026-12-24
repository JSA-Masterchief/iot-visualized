// Measure the LM2937's 5 V output on A0 (the Uno's ADC maximum is 5 V, so this is the largest reading possible).
// Wiring: input supply -> INPUT (pin 1), GND (pin 2) -> GND, OUTPUT (pin 3) -> A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("regulator output: ");
  Serial.print(v, 2);
  Serial.println(v > 4.8 ? " V  (in regulation)" : " V  (low: input below about 7 V?)");
  delay(500);
}
