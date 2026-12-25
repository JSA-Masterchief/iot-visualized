// 74LS04 hex inverter: drive 1A from D2 and read 1Y on D3. 1Y is the opposite of 1A.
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
