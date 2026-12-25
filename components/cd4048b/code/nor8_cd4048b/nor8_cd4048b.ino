// CD4048B expandable 8-input gate in NOR mode: Ka = Kb = Kc = 0 and Kd = 1, EXPAND = 0.
// Inputs A, B, C, D on D2..D5. E..H are tied LOW (unused, to VSS for this mode).
// J is read on A0. Expected: J = NOT(A OR B OR C OR D). J is HIGH only when all four are LOW.

const int IN_PIN[4] = {2, 3, 4, 5};   // A, B, C, D
const int J_PIN = A0;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(J_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 16; n++) {
    for (int i = 0; i < 4; i++) digitalWrite(IN_PIN[i], (n >> i) & 1);
    delay(5);
    int expected = (n == 0) ? 1 : 0;
    Serial.print("ABCD=");
    Serial.print(n);
    Serial.print("  J=");
    Serial.print(digitalRead(J_PIN));
    Serial.print("  expected=");
    Serial.println(expected);
    delay(300);
  }
  delay(2000);
}
