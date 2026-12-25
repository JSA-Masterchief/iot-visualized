// 74LS00: print the truth table of gate 1 (inputs on D2 and D3, output read on D4).
// Wiring: 1A -> D2, 1B -> D3, 1Y -> D4, VCC -> 5V, GND -> GND. Unused inputs 2A..4B -> GND.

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
