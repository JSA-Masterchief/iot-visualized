// Measure distance with the SEN-US01 in its GPIO mode (Trig and Echo, as an HC-SR04).
// The module is delivered for GPIO use; UART and I2C need resistors soldered on R4/R5 (manual).
const int TRIG = 9;
const int ECHO = 10;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 30000UL);
  if (us == 0) {
    Serial.println("no echo");
  } else {
    Serial.print(us * 0.0343 / 2.0, 1);   // speed of sound ~343 m/s
    Serial.println(" cm");
  }
  delay(200);
}
