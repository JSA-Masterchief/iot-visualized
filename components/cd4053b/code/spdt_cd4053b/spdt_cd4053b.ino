// CD4053B triple SPDT switch. A on D2 selects AX (A = 0) or AY (A = 1).
// AX is driven HIGH from D5. AY is driven LOW from D6. The A common (pin 14) is read on A0.
// Expect COMMON HIGH when A = 0 and LOW when A = 1. B and C are tied LOW, INH tied LOW.

const int A_PIN = 2;
const int AX_PIN = 5;
const int AY_PIN = 6;
const int ACOM_PIN = A0;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(AX_PIN, OUTPUT);
  digitalWrite(AX_PIN, HIGH);
  pinMode(AY_PIN, OUTPUT);
  digitalWrite(AY_PIN, LOW);
  pinMode(ACOM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(A_PIN, LOW);     // A = 0 selects AX
  delay(5);
  Serial.print("A=0 COMMON reads ");
  Serial.println(digitalRead(ACOM_PIN));

  digitalWrite(A_PIN, HIGH);    // A = 1 selects AY (driven LOW)
  delay(5);
  Serial.print("A=1 COMMON reads ");
  Serial.println(digitalRead(ACOM_PIN));
  delay(2000);
}
