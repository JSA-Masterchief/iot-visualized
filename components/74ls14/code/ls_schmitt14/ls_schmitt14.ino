// 74LS14 hex Schmitt-trigger inverter. Its inputs switch at two thresholds (hysteresis), so a slow or noisy edge is cleaned up.
// Wiring: 1A -> D2, 1Y -> D3, VCC -> 5V, GND -> GND. Unused inputs 2A..6A -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A = "); Serial.print(a);
    Serial.print("  ->  1Y = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
