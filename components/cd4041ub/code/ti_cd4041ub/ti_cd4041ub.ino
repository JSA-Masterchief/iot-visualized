// Drive input A of a CD4041UB from D2 and read its true output (E, pin 1) on D3 and its complement output (F, pin 2) on D4.
// Wiring: A (pin 3) -> D2, E (pin 1) -> D3, F (pin 2) -> D4, VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// Unused inputs B (pin 6), C (pin 10) and D (pin 13) are tied to GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  E (true)="); Serial.print(digitalRead(3));
    Serial.print("  F (complement)="); Serial.println(digitalRead(4));
  }
  delay(1000);
}
