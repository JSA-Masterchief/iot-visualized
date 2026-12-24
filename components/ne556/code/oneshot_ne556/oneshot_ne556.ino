// NE556 timer A as a one-shot: a LOW pulse from D2 starts a timed output pulse on OUT (A).
// Wiring: TRIG (A) pin 6 <- D2 through a 10 kOhm pull-up to 5V (idle HIGH),
//         OUT (A) pin 5 -> D3 (read), RESET (A) pin 4 -> 5V, CONT (A) pin 3 -> nothing (or 10 nF to GND),
//         THRES (A) pin 2 and DISCH (A) pin 1 -> timing RC (R = 10 kOhm from 5V to pin 2, C = 10 uF from pin 2 to GND).
//         Timer B pins 8 to 13 are not used: tie RESET (B) pin 10 to 5V and leave the rest open.
//         VCC pin 14 -> 5V, GND pin 7 -> GND.
// Pulse width = 1.1 x 10 kOhm x 10 uF, about 0.11 s.

const int TRIG_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, HIGH);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG_PIN, LOW);      // falling edge starts the pulse
  delay(5);
  digitalWrite(TRIG_PIN, HIGH);
  unsigned long start = millis();
  while (digitalRead(OUT_PIN) == LOW && millis() - start < 50) { }
  while (digitalRead(OUT_PIN) == HIGH) { }
  Serial.print("pulse length ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
