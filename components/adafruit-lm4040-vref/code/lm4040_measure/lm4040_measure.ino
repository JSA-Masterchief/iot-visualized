// Read the two LM4040 references with the Arduino's 5V analog reference and print the volts.
// Wiring: VIN -> 5V, GND -> GND, 2.048 -> A0, 4.096 -> A1. The outputs are for measuring only: do not power anything from them.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v1 = analogRead(A0) * 5.0 / 1023.0;
  float v2 = analogRead(A1) * 5.0 / 1023.0;
  Serial.print("2.048 pin: ");
  Serial.print(v1, 3);
  Serial.print(" V   4.096 pin: ");
  Serial.print(v2, 3);
  Serial.println(" V");
  delay(1000);
}
