// Read a Li-ion cell's voltage on A0 and estimate its charge.
// Wiring: cell + -> 100 kOhm -> A0 -> 100 kOhm -> GND; cell - -> GND
// The divider halves the voltage so 4.2 V reads as 2.1 V.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * 2.0;
  int pct = constrain((int)((v - 3.0) / (4.2 - 3.0) * 100), 0, 100);
  Serial.print(v, 2); Serial.print(" V  ~"); Serial.print(pct); Serial.println(" %");
  delay(2000);
}
