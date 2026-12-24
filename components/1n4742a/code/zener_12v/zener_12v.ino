// Read a zener regulator's output on A0 and compare it with the zener voltage.
// Wiring: 5V -> 470 Ohm -> zener cathode (band) -> A0; zener anode -> GND

const float ZENER_V = 12.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.print(" V (zener is ");
  Serial.print(ZENER_V, 1);
  Serial.println(" V)");
  delay(500);
}
