// 74LS280 parity: 6 data bits on A to F, G H I tied LOW; read the EVEN and ODD outputs
// Wiring: inputs on D2, D3, D4, D5, D6, D7, outputs on D8, D9. Other inputs are tied as the wiring list says.
// The loop tries every input combination and prints the output pin levels.
const int N_IN = 6;
const int IN_PIN[N_IN] = {2, 3, 4, 5, 6, 7};
const int N_OUT = 2;
const int OUT_PIN[N_OUT] = {8, 9};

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
