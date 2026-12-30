// Measure the 5 V output through a 10k / 10k divider on A0.
// Wiring: input supply (6.5 V to 12 V) -> VIN (pin 3), ADJ/GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.
// Ratio 10 / (10 + 10) = 0.5, so 5 V gives 2.5 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("LM1117-5.0 output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
