// 74LS11 AND gate 1: step through every input combination and print the output.
// Wiring: inputs on D2, D3, D4, output on D5, VCC -> 5V, GND -> GND.
// Gate 1: A = pin 1 (D2), B = pin 2 (D3), C = pin 13 (D4), Y = pin 12 (D5). Unused inputs are tied to GND.

const int IN[3] = {2, 3, 4};
const int OUT = 5;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}

void loop() {
  for (int v = 0; v < 8; v++) {
    for (int i = 0; i < 3; i++) {
      digitalWrite(IN[i], (v >> (2 - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < 3; i++) {
      Serial.print((v >> (2 - i)) & 1);
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
