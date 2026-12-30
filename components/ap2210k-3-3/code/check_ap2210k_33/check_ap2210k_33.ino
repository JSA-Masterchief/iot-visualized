// Measure the 3.3 V output of the AP2210K-3.3 through a 10k / 10k divider on A0.
// Wiring: supply -> IN, GND -> GND, OUT -> 10k -> A0, A0 -> 10k -> GND.
// Tie EN (pin 3) to IN.
// Ratio 0.5, so 3.3 V on OUT reads 1.65 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("AP2210K-3.3 output: ");
  Serial.print(adc / 0.5, 2);
  Serial.println(" V");
  delay(500);
}
