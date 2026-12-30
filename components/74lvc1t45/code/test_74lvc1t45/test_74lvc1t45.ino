// SN74LVC1T45 level translator
// A on D2 (5 V side), B read on D4 (3.3 V side).
// 
// DIR is tied HIGH, so data goes from the A side (5 V) to the B side (3.3 V).
const int N = 1;
const int A_PIN[N] = {2};
const int B_PIN[N] = {4};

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
