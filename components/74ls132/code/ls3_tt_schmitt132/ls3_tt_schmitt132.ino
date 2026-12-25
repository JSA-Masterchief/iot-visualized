// 74LS132 Schmitt NAND gate 1: step through every input combination and print the output.
// Wiring: inputs on D2, D3, output on D4, VCC -> 5V, GND -> GND.
// Gate 1: A = pin 1 (D2), B = pin 2 (D3), Y = pin 3 (D4). The Schmitt inputs are not tested for hysteresis here.

const int IN[2] = {2, 3};
const int OUT = 4;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 2; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    for (int i = 0; i < 2; i++) {
      digitalWrite(IN[i], (v >> (1 - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < 2; i++) {
      Serial.print((v >> (1 - i)) & 1);
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
