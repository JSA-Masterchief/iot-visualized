// 74F161A up counter
// Wiring: clock -> D2, QA -> D4, QB -> D5, QC -> D6, QD -> D7, VCC -> 5V, GND -> GND.
// CLK = pin 2 (D2). QA to QD = pins 14, 13, 12, 11 (D4 to D7). CLR, LOAD, ENP, ENT are tied HIGH (inactive, enabled). A to D are tied LOW.
const int CLK_PIN = 2;
const int QA_PIN = 4;
const int QB_PIN = 5;
const int QC_PIN = 6;
const int QD_PIN = 7;

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(QA_PIN, INPUT);
  pinMode(QB_PIN, INPUT);
  pinMode(QC_PIN, INPUT);
  pinMode(QD_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

int readCount() {
  return digitalRead(QA_PIN) + 2 * digitalRead(QB_PIN) + 4 * digitalRead(QC_PIN) + 8 * digitalRead(QD_PIN);
}

void loop() {
  for (int i = 0; i < 20; i++) {
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    Serial.print("count=");
    Serial.println(readCount());
  }
  Serial.println();
  delay(2000);
}
