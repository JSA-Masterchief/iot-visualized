// SN74LVC2G66 analog switches
// Switch 1 (D2 to D3, control D4) is tested. Switch 2 is wired the same way on D5, D6, D7.
// Switch 2 control (pin 3) is on D7; drive it HIGH as well.
// Control C on D4 (HIGH turns the switch ON). Signal side A is driven from D2, side B is read on D3.
// Only the ON state is tested: with the switch OFF, B floats and reads nothing reliable.
const int A_PIN = 2;
const int B_PIN = 3;
const int C_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, INPUT);
  pinMode(C_PIN, OUTPUT);
  digitalWrite(C_PIN, HIGH);     // switch ON
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    digitalWrite(A_PIN, v);
    delay(5);
    Serial.print("A="); Serial.print(v);
    Serial.print("  B="); Serial.println(digitalRead(B_PIN));
  }
  delay(2000);
}
