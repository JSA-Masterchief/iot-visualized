// 74LS148 8-to-3 priority encoder: try the inputs I0 to I3, with I4 to I7 and EI tied low
// Wiring: inputs on D2, D3, D4, D5, outputs on D9, D10, D11, D12, D13. Other inputs are tied as the wiring list says.
// The loop tries every input combination and prints the output pin levels.
const int N_IN = 4;
const int IN_PIN[N_IN] = {2, 3, 4, 5};
const int N_OUT = 5;
const int OUT_PIN[N_OUT] = {9, 10, 11, 12, 13};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < N_IN; i++) pinMode(IN_PIN[i], OUTPUT);
  for (int j = 0; j < N_OUT; j++) pinMode(OUT_PIN[j], INPUT);
}

void loop() {
  for (int v = 0; v < (1 << N_IN); v++) {
    for (int i = 0; i < N_IN; i++) digitalWrite(IN_PIN[i], (v >> (N_IN - 1 - i)) & 1);
    delay(5);
    for (int i = 0; i < N_IN; i++) Serial.print((v >> (N_IN - 1 - i)) & 1);
    Serial.print(" ->");
    for (int j = 0; j < N_OUT; j++) Serial.print(digitalRead(OUT_PIN[j]));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
