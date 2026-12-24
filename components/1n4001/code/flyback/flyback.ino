// Measure the drop across a 1N4001 in forward conduction.
// Wiring: 5V -> 1N4001 anode; cathode -> A0 -> 1 kOhm -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.println(" V at the cathode (about 0.7 V less than 5 V when it conducts)");
  delay(500);
}
