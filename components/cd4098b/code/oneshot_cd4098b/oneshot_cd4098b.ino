// CD4098B dual monostable, channel 1 used.
// +TR(1) (pin 4) driven from D2, -TR(1) (pin 5) tied to GND so the rising edge triggers.
// Q1 (pin 6) read on D3. Rx = 100 kOhm from RxCx(1) to 5 V. Cx = 1 uF film capacitor from Cx1 to RxCx(1).
// Expected pulse width: 0.5 x 100k x 1u = 50 ms.

const int TRIG = 2;
const int Q1_PIN = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  digitalWrite(TRIG, LOW);
  pinMode(Q1_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("expected pulse width 50 ms");
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(200);
  unsigned long t0 = micros();
  digitalWrite(TRIG, HIGH);                      // rising edge on +TR(1)
  while (digitalRead(Q1_PIN) == LOW && micros() - t0 < 500000UL) {}
  unsigned long rise = micros();
  while (digitalRead(Q1_PIN) == HIGH && micros() - rise < 500000UL) {}
  unsigned long width = micros() - rise;
  Serial.print("Q1 high time (ms): ");
  Serial.println(width / 1000.0);
}
