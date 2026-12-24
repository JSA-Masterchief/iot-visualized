// 74HC4017: step the counter with a clock on D2 and show which output is HIGH.
// Wiring: CP (pin 14) -> D2, Q0 (pin 3) -> D3, Q1 (pin 2) -> D4 (read), MR (pin 15) -> GND, CE (pin 13) -> GND,
//         VCC (pin 16) -> 5V, GND (pin 8) -> GND.

const int CLK = 2;
const int Q0 = 3;
const int Q1 = 4;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(Q0, INPUT);
  pinMode(Q1, INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CLK, HIGH);            // low-to-high edge advances the count
    delay(5);
    digitalWrite(CLK, LOW);
    delay(5);
    Serial.print("Q0=");
    Serial.print(digitalRead(Q0));
    Serial.print(" Q1=");
    Serial.println(digitalRead(Q1));
  }
  delay(1000);
}
