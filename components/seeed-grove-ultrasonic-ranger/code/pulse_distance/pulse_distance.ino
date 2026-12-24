// Grove ultrasonic ranger on one pin: a 10 us trigger pulse, then the echo comes back on the same pin
// as a high pulse whose length is the round trip. 2 to 350 cm (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D7 (NC left unconnected).

const int SIG_PIN = 7;

void setup() {
  Serial.begin(9600);
}

void loop() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);     // trigger: at least 10 us high
  delayMicroseconds(10);
  digitalWrite(SIG_PIN, LOW);

  pinMode(SIG_PIN, INPUT);
  unsigned long us = pulseIn(SIG_PIN, HIGH, 30000UL);   // 30 ms timeout, about 5 m
  if (us == 0) {
    Serial.println("no echo: out of range or nothing in view");
  } else {
    Serial.print(us / 58.0, 1);     // sound travels about 58 us per cm for the round trip
    Serial.println(" cm");
  }
  delay(200);
}
