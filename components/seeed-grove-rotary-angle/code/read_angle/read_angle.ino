// Grove rotary angle sensor on A0. The output goes from 0 to VCC over the knob's 300 degrees, linearly (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);                  // 0 to 1023 across the travel
  float angle = raw * 300.0 / 1023.0;
  Serial.print("angle: ");
  Serial.print(angle, 1);
  Serial.println(" degrees");
  delay(200);
}
