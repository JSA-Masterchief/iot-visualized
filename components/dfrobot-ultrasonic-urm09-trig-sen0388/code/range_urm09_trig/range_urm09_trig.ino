// Trigger the URM09 on D7 and time the echo on the same pin (the wiki says D is TRIG/ECHO multiplexed).
const int SIG_PIN = 7;

void setup() {
  Serial.begin(9600);
}

void loop() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  unsigned long us = pulseIn(SIG_PIN, HIGH, 30000UL);
  if (us == 0) {
    Serial.println("no echo");
  } else {
    // Round trip at about 343 m/s is about 58 us per cm.
    Serial.print("distance cm: ");
    Serial.println(us / 58.0);
  }
  delay(200);
}
