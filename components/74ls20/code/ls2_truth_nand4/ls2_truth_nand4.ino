// 74LS20 NAND gate 1: step through every input combination and print the output.
// Wiring: inputs on D2, D3, D4, D5, output on D6, VCC -> 5V, GND -> GND.
// Gate 1: A = pin 1 (1A), B = pin 2 (1B), C = pin 4 (1C), D = pin 5 (1D), Y = pin 6 (1Y). Only 16 combinations.

const int IN[4] = {2, 3, 4, 5};
const int OUT = 6;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    for (int i = 0; i < 4; i++) {
      digitalWrite(IN[i], (v >> (3 - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < 4; i++) {
      Serial.print(String((v >> (3 - i)) & 1));
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
