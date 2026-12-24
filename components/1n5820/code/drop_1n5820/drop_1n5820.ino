// Measure the drop across the 1N5820. A is on 5V, K goes to A0 and to GND through 10 kOhm.
// Reading at K is close to 5 V minus the forward drop, so the drop = 5 V - reading.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("cathode: ");
  Serial.print(v, 3);
  Serial.print(" V, drop about ");
  Serial.print(5.0 - v, 3);
  Serial.println(" V");
  delay(500);
}
