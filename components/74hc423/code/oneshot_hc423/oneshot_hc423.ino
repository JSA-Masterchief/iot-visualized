// 74HC423 dual retriggerable monostable, monostable 1 used.
// 1B (pin 2) driven from D2 (rising edge triggers). 1A tied LOW, 1R tied HIGH (reset off).
// Rx = 100 kOhm from 1RxCx to 5 V, Cx = 1 uF film capacitor from 1Cx to 1RxCx.
// Expected pulse width: 0.45 x 100k x 1u = 45 ms. Output 1Q (pin 13) read on D3.

const int TRIG = 2;
const int Q1_PIN = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  digitalWrite(TRIG, LOW);
  pinMode(Q1_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("expected pulse width 45 ms");
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(200);
  unsigned long t0 = micros();
  digitalWrite(TRIG, HIGH);                 // rising edge on 1B
  while (digitalRead(Q1_PIN) == LOW && micros() - t0 < 500000UL) {}
  unsigned long rise = micros();
  while (digitalRead(Q1_PIN) == HIGH && micros() - rise < 500000UL) {}
  unsigned long width = micros() - rise;
  Serial.print("1Q high time (ms): ");
  Serial.println(width / 1000.0);
}
