// LM334 current check: the LM334 pushes current through a 1 kOhm sense resistor to ground.
// Read the voltage across it on A0 and print the current in mA (I = V / R).
const float R_SENSE = 1000.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  float milliamps = volts / R_SENSE * 1000.0;
  Serial.print("I = ");
  Serial.print(milliamps, 3);
  Serial.println(" mA");
  delay(500);
}
