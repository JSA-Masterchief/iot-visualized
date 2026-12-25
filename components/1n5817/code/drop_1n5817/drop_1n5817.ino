// Measure the forward drop of a Schottky diode at a few milliamps.
// Wiring: 5 V -> 220 Ohm -> A1 -> diode anode; diode cathode -> A0 -> 1 kOhm -> GND.
// The drop is the anode voltage minus the cathode voltage.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float va = analogRead(A1) * 5.0 / 1023.0;
  float vc = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("forward drop: ");
  Serial.print(va - vc, 3);
  Serial.println(" V");
  delay(500);
}
