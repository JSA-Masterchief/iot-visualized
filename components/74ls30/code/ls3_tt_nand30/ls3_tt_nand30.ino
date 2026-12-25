// 74LS30 8-input NAND: step through every input combination and print the output.
// Wiring: inputs on D2, D3, D4, D5, D6, D7, D8, D9, output on D10, VCC -> 5V, GND -> GND.
// Inputs A..H = pins 1..6, 11, 12 (D2..D9). Y = pin 8 (D10). Prints 256 rows.

const int IN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int OUT = 10;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 8; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}

void loop() {
  for (int v = 0; v < 256; v++) {
    for (int i = 0; i < 8; i++) {
      digitalWrite(IN[i], (v >> (7 - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < 8; i++) {
      Serial.print((v >> (7 - i)) & 1);
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
