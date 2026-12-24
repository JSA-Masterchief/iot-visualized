// HC-SR04 on an Arduino Uno: print the distance in centimetres.
// Wiring: VCC -> 5V, TRIG -> D9, ECHO -> D10, GND -> GND

const int TRIG = 9;
const int ECHO = 10;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
  digitalWrite(TRIG, LOW);
  Serial.begin(9600);
}

void loop() {
  // a clean 10 microsecond trigger pulse starts one measurement
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);

  // ECHO stays high for the sound's round trip; give up after 30 ms (about 5 m)
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);

  if (us == 0) {
    Serial.println("no echo (out of range)");
  } else {
    float cm = us / 58.0;          // 343 m/s, there and back
    Serial.print(cm, 1);
    Serial.println(" cm");
  }
  delay(100);                      // let the last echo die out
}
