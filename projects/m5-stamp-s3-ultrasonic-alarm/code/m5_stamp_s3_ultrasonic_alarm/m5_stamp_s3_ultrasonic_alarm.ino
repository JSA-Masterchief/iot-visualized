// Distance alarm on an M5Stamp S3: Grove ultrasonic SIG on G5, buzzer G6, alarm LED G7 (through 220 Ohm).
const int SIG_PIN = 5;
const int BUZZ_PIN = 6;
const int LED_PIN = 7;
const long ALARM_CM = 30;

long readCm() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  long us = pulseIn(SIG_PIN, HIGH, 25000);
  if (us == 0) return -1;
  return us / 58;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  long cm = readCm();
  Serial.print("distance "); Serial.print(cm); Serial.println(" cm");
  bool close = cm > 0 && cm < ALARM_CM;
  digitalWrite(LED_PIN, close ? HIGH : LOW);
  if (close) tone(BUZZ_PIN, 2200, 150); else noTone(BUZZ_PIN);
  delay(150);
}
