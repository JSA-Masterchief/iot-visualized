// 74HCT573 latch
// Shows the latch following D while LE is HIGH, then holding.
// 
// LE on D2, channel 1 D on D3, channel 1 Q on D5; channel 2 D on D4, channel 2 Q on D6. Other D inputs tied LOW.
const int LE_PIN = 2, D1_PIN = 3, D2_PIN = 4, Q1_PIN = 5, Q2_PIN = 6;

void setup() {
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  pinMode(D2_PIN, OUTPUT);
  pinMode(Q1_PIN, INPUT);
  pinMode(Q2_PIN, INPUT);
}

void loop() {
  digitalWrite(LE_PIN, HIGH);           // transparent: Q follows D
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(D2_PIN, LOW);
  delay(5);
  Serial.print("LE=1 D1=1 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));

  digitalWrite(LE_PIN, LOW);            // latched: Q holds
  digitalWrite(D1_PIN, LOW);
  digitalWrite(D2_PIN, HIGH);
  delay(5);
  Serial.print("LE=0 D1=0 -> Q1="); Serial.print(digitalRead(Q1_PIN));
  Serial.print(" Q2="); Serial.println(digitalRead(Q2_PIN));
  delay(2000);
}
