// LM4041 reference check: the cathode goes through a 1 kOhm resistor from 5 V, anode at GND.
// The reference holds about 1.225 V across itself. Read it on A0 and print the value.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("reference = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
