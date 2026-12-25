// 74LS02 NOR gate 1: step through every input combination and print the output.
// Wiring: inputs on D2, D3, output on D4, VCC -> 5V, GND -> GND.
// Gate 1: A = pin 2 (1A), B = pin 3 (1B), Y = pin 4 (1Y). Unused inputs are tied to GND.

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
      Serial.print(String((v >> (1 - i)) & 1));
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
