// 74HCT4020 14-stage ripple counter. The count advances on each FALLING edge of CP (pin 10).
// CP on D2. Q1 (pin 9, divide by 2) is read on D3 and Q4 (pin 7, divide by 16) on D4. MR is tied LOW.
// Q2 and Q3 are not read. After 16 pulses Q4 changes once.
const int CP_PIN = 2, Q1_PIN = 3, Q4_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(CP_PIN, OUTPUT);
  digitalWrite(CP_PIN, HIGH);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q4_PIN, INPUT);
}

void loop() {
  for (int k = 1; k <= 32; k++) {
    digitalWrite(CP_PIN, HIGH);
    delay(2);
    digitalWrite(CP_PIN, LOW);           // falling edge counts
    delay(2);
    Serial.print("pulse "); Serial.print(k);
    Serial.print("  Q1="); Serial.print(digitalRead(Q1_PIN));
    Serial.print("  Q4="); Serial.println(digitalRead(Q4_PIN));
  }
  delay(3000);
}
