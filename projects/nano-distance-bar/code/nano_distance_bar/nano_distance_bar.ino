// Distance on a 10-bar graph: the closer the object, the more bars light (100 cm down to 10 cm).
// Wiring: HC-SR04 VCC -> 5V, TRIG -> A0, ECHO -> A1, GND -> GND_1
//         bar graph P1..P10 -> D2..D11 through 220 Ohm each; P11..P20 -> GND_1
// Libraries: none. A0 and A1 are used as ordinary digital pins here.

const int TRIG_PIN = A0;
const int ECHO_PIN = A1;
const int BAR_PIN[10] = {2, 3, 4, 5, 6, 7, 8, 9, 10, 11};

long readCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long us = pulseIn(ECHO_PIN, HIGH, 30000);   // 30 ms timeout
  if (us == 0) return 999;                    // no echo: treat as far away
  return us / 58;
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  for (int i = 0; i < 10; i++) pinMode(BAR_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  long cm = readCm();
  int level = constrain(map(cm, 100, 10, 0, 10), 0, 10);   // 100 cm = 0 bars, 10 cm = 10 bars
  for (int i = 0; i < 10; i++) digitalWrite(BAR_PIN[i], i < level ? HIGH : LOW);
  Serial.println(cm);
  delay(60);
}
