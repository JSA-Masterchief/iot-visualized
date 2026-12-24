// Read the 5 V output of a D24V50F5 step-down regulator on A0.
// Wiring: VOUT -> A0 (5 V is inside the Uno's 0 to 5 V input range), GND -> GND.
// VIN takes 6 to 38 V from a separate supply. The Uno's 5 V pin is too low for it.

const float EXPECTED = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("output ");
  Serial.print(v, 2);
  Serial.print(" V (expected ");
  Serial.print(EXPECTED, 2);
  Serial.println(" V)");
  delay(500);
}
