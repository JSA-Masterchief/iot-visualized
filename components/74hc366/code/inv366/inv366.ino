// 74HC366: buffer 1 inverts. OE1 and OE2 are tied LOW (outputs enabled). Other inputs are tied LOW.
// Wiring: 1A (pin 2) -> D2, 1Y (pin 3) -> D3, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=1, A=1 gives Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int a = 0; a < 2; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
