// 74HCT244: buffer 1 (1A1 to 1Y1), non-inverting. 1OE is tied LOW (enabled), 2OE is tied HIGH (disabled).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 18) -> D3, 1OE (pin 1) -> GND, 2OE (pin 19) -> 5V,
// 1A2 to 1A4 and 2A1 to 2A4 tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: D2 HIGH gives D3 HIGH; D2 LOW gives D3 LOW.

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
