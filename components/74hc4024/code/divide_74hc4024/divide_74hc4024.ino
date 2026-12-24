// 74HC4024: count clock pulses on CP (pin 1) and read Q1 (pin 12) and Q2 (pin 11) to see the divide-by-2 and divide-by-4.
// Wiring: CP (1) <- D2, MR (2) -> GND, Q1 (12) -> D3 (read), Q2 (11) -> D4 (read), VCC (14) -> 5V, GND (7) -> GND.

const int CP = 2, Q1 = 3, Q2 = 4;

void setup() {
  pinMode(CP, OUTPUT);
  pinMode(Q1, INPUT);
  pinMode(Q2, INPUT);
  digitalWrite(CP, HIGH);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CP, LOW);
    delay(5);
    digitalWrite(CP, HIGH);
    delay(5);
    Serial.print("Q1="); Serial.print(digitalRead(Q1));
    Serial.print(" Q2="); Serial.println(digitalRead(Q2));
  }
  delay(1000);
}
