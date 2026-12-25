// 74HC640: DIR LOW carries B to A. OE is LOW (enabled). Bit 1 is inverting.
// Wiring: B1 (pin 18) -> D2, A1 (pin 2) -> D3, DIR (pin 1) and OE (pin 19) tied LOW, B2 to B8 left open, VCC -> 5V, GND -> GND.
// Expected: B1=0 gives A1=1, B1=1 gives A1=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int b = 0; b < 2; b++) {
    digitalWrite(2, b);
    delay(5);
    Serial.print("B1="); Serial.print(b);
    Serial.print("  A1="); Serial.println(digitalRead(3));
  }
}

void loop() {}
