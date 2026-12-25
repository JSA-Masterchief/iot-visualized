// 74HCT541: buffer 1 (A1 to Y1), non-inverting. Both enables are tied LOW (outputs active).
// Wiring: A1 (pin 2) -> D2, Y1 (pin 18) -> D3, OE1 (pin 1) -> GND, OE2 (pin 19) -> GND,
// A2 to A8 (pins 3 to 9) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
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
    Serial.print("A1="); Serial.print(v);
    Serial.print(" -> Y1="); Serial.println(digitalRead(3));
  }
  delay(2000);
}
