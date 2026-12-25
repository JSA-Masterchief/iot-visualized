// 74LS688 identity comparator: P0 against Q0, all other bits tied LOW; P=Q goes LOW when they match
// Wiring: inputs on D2, D3, outputs on D4. Other inputs are tied as the wiring list says.
// The loop tries every input combination and prints the output pin levels.
const int N_IN = 2;
const int IN_PIN[N_IN] = {2, 3};
const int N_OUT = 1;
const int OUT_PIN[N_OUT] = {4};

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
