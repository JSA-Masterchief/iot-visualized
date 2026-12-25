// 74HC30: an 8-input NAND. Only A and B are driven here; C to H are tied HIGH (to 5V), which does not change the output.
// Wiring: A (pin 1) -> D2, B (pin 2) -> D3, Y (pin 8) -> D4, C to H (pins 3 to 6, 11, 12) -> 5V, VCC -> 5V, GND -> GND.
// Expected: Y = NOT(A AND B) because the other six inputs are HIGH.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print("  Y="); Serial.println(digitalRead(4));
  }
}

void loop() {}
