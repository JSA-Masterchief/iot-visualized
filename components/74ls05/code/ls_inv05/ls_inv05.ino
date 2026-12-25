// 74LS05 hex inverter with OPEN-COLLECTOR outputs. A 1 on 1Y only comes from a pull-up resistor.
// Wiring: 1A -> D2, 1Y -> D3, VCC -> 5V, GND -> GND. Unused inputs 2A..6A -> GND.
// The internal pull-up on D3 is weak (about 35 kOhm): it is enough for this test, not for a real design (use 1-10 kOhm to 5 V).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT_PULLUP);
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
