// 74HCT4066 analog switch
// Turns switch 1 ON and checks that the Z terminal follows Y.
// 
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
