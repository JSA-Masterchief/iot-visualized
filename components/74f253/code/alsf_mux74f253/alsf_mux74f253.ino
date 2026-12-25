// 74F253 dual 4-to-1 mux, section 1 used. Select A = pin 14 (D4), B = pin 2 (D5); data 1C0 = pin 6 (D2), 1C1 = pin 5 (D3).
// Output 1Y = pin 7 (D6). 1G (pin 1) is tied LOW (enabled). 1C2 and 1C3 are tied LOW.
const int D0_PIN = 2;
const int D1_PIN = 3;
const int SELA_PIN = 4;
const int SELB_PIN = 5;
const int Y_PIN = 6;

void setup() {
  Serial.begin(9600);
  pinMode(D0_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(SELA_PIN, OUTPUT);
  pinMode(SELB_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  digitalWrite(D0_PIN, HIGH);   // 1C0 = 1
  digitalWrite(D1_PIN, LOW);    // 1C1 = 0
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(SELB_PIN, LOW);
    digitalWrite(SELA_PIN, sel);
    delay(5);
    Serial.print("A=");
    Serial.print(sel);
    Serial.print(" B=0 -> 1Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
