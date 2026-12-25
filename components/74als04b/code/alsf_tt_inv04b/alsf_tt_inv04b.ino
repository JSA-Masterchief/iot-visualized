// 74ALS04B inverter 1: step through every input combination and print the output.
// Wiring: inputs on D2, output on D3, VCC -> 5V, GND -> GND.
// Inverter 1: input = pin 1 (D2), output = pin 2 (D3).

const int IN[1] = {2};
const int OUT = 3;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 1; i++) pinMode(IN[i], OUTPUT);
  pinMode(OUT, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    for (int i = 0; i < 1; i++) {
      digitalWrite(IN[i], (v >> (0 - i)) & 1);
    }
    delay(5);
    for (int i = 0; i < 1; i++) {
      Serial.print((v >> (0 - i)) & 1);
    }
    Serial.print(" -> ");
    Serial.println(digitalRead(OUT));
  }
  Serial.println();
  delay(2000);
}
