// Measure a 7805's output on A0 (it is 5 V, the most the Uno's ADC can read).
// Wiring: 9-12 V supply -> 7805 IN; 7805 GND -> GND (shared with the Uno); 7805 OUT -> A0

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("7805 output: ");
  Serial.print(v, 2);
  Serial.println(v > 4.8 ? " V  (in regulation)" : " V  (low: input below ~7 V?)");
  delay(500);
}
