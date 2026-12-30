// LM2596-ADJ: measure the 5.0 V output through a 10k / 10k divider on A0.
// Wiring: supply -> VIN (pin 1), GND (pin 3) -> GND, ON/OFF (pin 5) -> GND (on), output after the inductor -> 10k -> A0, A0 -> 10k -> GND.
// Example: R1 = 1k (FB to GND) and R2 = 3.06k (output to FB) gives about 5 V.
// Ratio 0.5, so 5.0 V reads 2.50 V on A0.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 / 0.5;
  Serial.print("LM2596-ADJ output: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
