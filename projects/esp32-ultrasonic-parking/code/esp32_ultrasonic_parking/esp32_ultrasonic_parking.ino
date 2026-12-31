// Parking sensor on an ESP32 DevKitM-1.
// Grove ultrasonic ranger on GPIO13 (one wire for trigger and echo),
// passive buzzer on GPIO25, LED on GPIO26.

const int SIG_PIN = 13;
const int BUZZ_PIN = 25;
const int LED_PIN = 26;

// Returns the distance in centimetres, or -1 if there is no echo.
int distanceCm() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);         // trigger pulse
  delayMicroseconds(5);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  unsigned long us = pulseIn(SIG_PIN, HIGH, 30000);
  if (us == 0) return -1;
  return us / 58;                      // round trip at about 343 m/s
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2200, 8);
  ledcWriteTone(BUZZ_PIN, 0);
}

void loop() {
  int d = distanceCm();
  Serial.print("distance: ");
  Serial.print(d);
  Serial.println(" cm");

  if (d < 0 || d > 60) {
    ledcWriteTone(BUZZ_PIN, 0);
    digitalWrite(LED_PIN, LOW);
    delay(200);
    return;
  }
  if (d <= 10) {
    digitalWrite(LED_PIN, HIGH);
    ledcWriteTone(BUZZ_PIN, 2200);
    delay(100);
    return;
  }
  // beep gap grows with distance: 30 cm gives about 0.5 s, 10 cm gives about 0.1 s
  digitalWrite(LED_PIN, LOW);
  int gap = map(d, 10, 60, 100, 600);
  ledcWriteTone(BUZZ_PIN, 2200);
  delay(90);
  ledcWriteTone(BUZZ_PIN, 0);
  delay(gap);
}
