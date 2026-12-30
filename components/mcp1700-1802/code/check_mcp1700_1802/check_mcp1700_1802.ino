// Measure the 1.8 V output through a 10k / 10k divider on A0.
// Wiring: input 2.3 V to 6.0 V -> VIN (pin 3), GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.
// Ratio 0.5, so 1.8 V reads 0.90 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("MCP1700 1.8 V output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
