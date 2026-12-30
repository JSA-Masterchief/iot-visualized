// SN74LVC2T45 level translator
// Two channels: A1 on D2 to B1 on D4, A2 on D3 to B2 on D5.
// 
// DIR is tied HIGH, so data goes from the A side (5 V) to the B side (3.3 V).
const int N = 2;
const int A_PIN[N] = {2, 3};
const int B_PIN[N] = {4, 5};

void setup() {
  Serial.begin(9600);
  for (int c = 0; c < N; c++) {
    pinMode(A_PIN[c], OUTPUT);
    pinMode(B_PIN[c], INPUT);
  }
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    for (int c = 0; c < N; c++) digitalWrite(A_PIN[c], v);
    delay(5);
    Serial.print("A="); Serial.print(v); Serial.print(" -> B=");
    for (int c = 0; c < N; c++) Serial.print(digitalRead(B_PIN[c]));
    Serial.println();
  }
  delay(2000);
}
