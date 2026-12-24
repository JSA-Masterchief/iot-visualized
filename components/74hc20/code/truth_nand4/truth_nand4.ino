// Print the truth table of gate 1: inputs driven from D2, D3, D5, D6, output read on D4.
// Wiring: 1A -> D2, 1B -> D3, 1C -> D5, 1D -> D6, 1Y -> D4, VCC -> 5V, GND -> GND.
// Tie every unused input of the other gates to GND.

const int IN_PINS[] = {2, 3, 5, 6};
const int N = sizeof(IN_PINS) / sizeof(IN_PINS[0]);

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < N; i++) pinMode(IN_PINS[i], OUTPUT);
  pinMode(4, INPUT);
  for (int v = 0; v < (1 << N); v++) {
    for (int i = 0; i < N; i++) {
      int bit = (v >> (N - 1 - i)) & 1;
      digitalWrite(IN_PINS[i], bit);
      Serial.print(bit);
      Serial.print(' ');
    }
    delay(2);
    Serial.print("-> ");
    Serial.println(digitalRead(4));
  }
}

void loop() {}
