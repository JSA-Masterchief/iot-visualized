// Read the voltage across a series diode: the supply minus the diode drop.
// Wiring: 5V -> 220 Ohm -> diode anode; diode cathode -> A0 -> 1 kOhm -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("voltage at the cathode: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
