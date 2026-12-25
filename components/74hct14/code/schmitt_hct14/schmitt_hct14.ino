// 74HCT14: inverter 1 is a Schmitt trigger. D2 drives the input, D3 reads the output.
// Wiring: 1A (pin 1) -> D2, 1Y (pin 2) -> D3, 2A (pin 3), 3A (pin 5), 4A (pin 9), 5A (pin 11), 6A (pin 13) tied LOW,
// VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Expected: D2 HIGH gives D3 LOW; D2 LOW gives D3 HIGH.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(2, v);
    delay(5);
    Serial.print("A="); Serial.print(v);
    Serial.print(" -> Y="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
