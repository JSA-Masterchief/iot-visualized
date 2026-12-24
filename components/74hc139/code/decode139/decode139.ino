// 74HC139 decoder 1: step A/B through 0-3 and print which output went low.
// Wiring: 1A -> D2, 1B -> D3, 1G -> GND, 1Y0..1Y3 -> D4..D7, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  for (int p = 4; p <= 7; p++) pinMode(p, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    digitalWrite(2, n & 1); digitalWrite(3, (n >> 1) & 1); delay(2);
    Serial.print("select "); Serial.print(n); Serial.print(" -> Y0..Y3 = ");
    for (int p = 4; p <= 7; p++) Serial.print(digitalRead(p));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
