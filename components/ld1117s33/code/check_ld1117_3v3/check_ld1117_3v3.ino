// Measure the output with a 10k / 10k divider from VOUT to A0 and from A0 to GND.
// Ratio 10 / (10 + 10) = 0.5, so the 3.3 V output reads 1.65 V on A0.
// Wiring: input supply -> VIN (pin 3), ADJ/GND (pin 1) -> GND, VOUT (pin 2) -> 10k -> A0, A0 -> 10k -> GND.

void setup() {{
  Serial.begin(9600);
}}

void loop() {{
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float v = adc / 0.5;
  Serial.print("LD1117S33 output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}}
