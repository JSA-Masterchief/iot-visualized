// A1324 on A0: field strength in gauss.
// Wiring: VCC -> 5V, GND -> GND, VOUT -> A0

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  float gauss = (v - 2.5) / 0.005;        // 5 mV per gauss around mid-supply
  Serial.print(gauss, 0);
  Serial.println(" G");
  delay(200);
}
