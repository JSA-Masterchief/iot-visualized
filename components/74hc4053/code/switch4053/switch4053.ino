// 74HC4053 switch A: route either A0 or A1 to COM A and measure it on A0 of the Arduino.
// Wiring: S0 -> D2, E -> GND, VEE -> GND, COM A -> A0, A0 pin of chip -> 1.5 V source, A1 pin -> 3.3V, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int s = 0; s < 2; s++) {
    digitalWrite(2, s); delay(5);
    float v = analogRead(A0) * 5.0 / 1023.0;
    Serial.print("S0 = "); Serial.print(s); Serial.print("  COM A = "); Serial.print(v, 2); Serial.println(" V");
  }
  delay(1000);
}
