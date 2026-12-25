// Print the distance in cm
// Measures distance with the GPIO ultrasonic unit and prints it in centimetres.
// Wiring: TRIG (yellow) -> D7, ECHO (white) -> D8, plus 5V and GND.
// The docs: range 2 cm to 450 cm, one measurement about every 50 ms, longer delay past 3.5 m.
// The 10 microsecond trigger pulse is the usual width for this kind of sensor; check the datasheet if readings fail.
// The echo pulse is as long as the sound takes to go out and back: about 58 microseconds per centimetre.
const int TRIG = 7;
const int ECHO = 8;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000);  // stop waiting after 30 ms
  if (us == 0) {
    Serial.println("no echo");
  } else {
    Serial.print(us / 58.0);
    Serial.println(" cm");
  }
  delay(100);
}
