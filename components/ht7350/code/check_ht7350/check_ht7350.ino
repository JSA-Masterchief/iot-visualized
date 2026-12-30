// Measure the 5.0 V output of the HT7350 through a 10k / 10k divider on A0.
// Wiring: supply -> IN, GND -> GND, OUT -> 10k -> A0, A0 -> 10k -> GND.
// Ratio 0.5, so 5.0 V on OUT reads 2.50 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("HT7350 output: ");
  Serial.print(adc / 0.5, 2);
  Serial.println(" V");
  delay(500);
}
