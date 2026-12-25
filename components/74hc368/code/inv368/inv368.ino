// 74HC368: buffer 1 is an inverter when enabled. 1OE is LOW (enabled); 2OE is HIGH (group 2 disabled).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 3) -> D3, 1OE (pin 1) -> GND, 2OE (pin 15) -> 5V,
// 1A2 (pin 4), 1A3 (pin 6), 1A4 (pin 10), 2A1 (pin 12), 2A2 (pin 14) tied LOW, VCC -> 5V, GND -> GND.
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
    Serial.print("1A1="); Serial.print(v);
    Serial.print(" -> 1Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
